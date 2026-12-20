"""Live transport check: start `python -m study --view` first."""
import asyncio
from collections import Counter
import json
import os
from urllib.request import urlopen

import compas_pb
from websockets.asyncio.client import connect


def decode(frame):
    if frame[:1] != b"\x00":
        return [compas_pb.pb_load_bts(frame)]
    messages = []
    offset = 1
    while offset < len(frame):
        size = int.from_bytes(frame[offset:offset+4], "little")
        offset += 4
        messages.append(compas_pb.pb_load_bts(frame[offset:offset+size]))
        offset += size
    return messages


async def receive(ws, *, duration=.3):
    messages = []
    loop = asyncio.get_running_loop()
    deadline = loop.time() + duration
    while loop.time() < deadline:
        try:
            messages.extend(decode(await asyncio.wait_for(ws.recv(),deadline-loop.time())))
        except asyncio.TimeoutError:
            break
    return [m for m in messages if isinstance(m,dict)]


async def main():
    address=f"127.0.0.1:{int(os.environ.get('ADVENT_VIEWER_PORT', '9001'))}"
    with urlopen(f"http://{address}/scene-generation",timeout=5) as response:
        generation=response.read()
        assert len(generation)==32
        assert response.headers["Cache-Control"]=="no-store"
    with urlopen(f"http://{address}",timeout=5) as response:
        html=response.read()
        assert b'<meta name="village-scene" content="'+generation+b'">' in html
        assert b'<script defer src="/reload-scene.js"></script>' in html
    async with connect(f"ws://{address}/ws?workspace=main",max_size=4*1024*1024) as ws:
        messages=await receive(ws,duration=2)
        ui=[m for m in messages if m.get("dispatch")=="ui"]
        buttons={m["text"]:m["guid"] for m in ui if m.get("type")=="button"}
        assert len(ui)==13 and {"Live calendar","Wiring underneath","Base board box"}<=buttons.keys(),ui
        assert not set(buttons).intersection({"Explode houses","Show LED trays","December 1"})
        slider=next(m["guid"] for m in ui if m.get("type")=="slider")
        explode=next(m["guid"] for m in ui if m.get("type")=="checkbox")

        async def press(label):
            await ws.send(json.dumps({"dispatch":"ui_callback","action":buttons[label]}))

        async def select(day):
            await ws.send(json.dumps({"dispatch":"ui_callback","action":slider,"value":day}))
            return await receive(ws)

        def levels(messages):
            return [m.get("emissive_intensity",0) for m in messages if m.get("dispatch")=="material"]

        for day in (0,1,12,24):
            counts=Counter(level==0 for level in levels(await select(day)))
            assert counts[True]==(24-day)*3 and counts[False]==day*3,counts
        # Start assembled: another tab may have left the village exploded.
        await ws.send(json.dumps({"dispatch":"ui_callback","action":explode,"value":False}))
        await receive(ws,duration=1.5)
        await ws.send(json.dumps({"dispatch":"ui_callback","action":explode,"value":True}))
        exploded=await receive(ws,duration=1.5)
        moves=[m for m in exploded if m.get("type")=="apply_transform"]
        assert sum(m.get("type")=="camera_position" for m in exploded)==1
        assert len(moves)>=24*5*10,len(moves)  # several animation frames
        await ws.send(json.dumps({"dispatch":"ui_callback","action":explode,"value":False}))
        assert any(m.get("type")=="apply_transform" for m in await receive(ws,duration=1.5))
        await press("Wiring underneath")
        below=await receive(ws)
        assert sum(m.get("type")=="camera_position" for m in below)==1
        await press("Overview")
        await receive(ws)
        await select(12)
        await press("Play daily lights")
        animated=levels(await receive(ws,duration=.9))
        assert len(animated)>72 and len(set(animated))>4,animated
        await press("Pause lights")
        await receive(ws)
        assert not levels(await receive(ws))
        await select(0)
        await press("Christmas finale")
        finale=levels(await receive(ws,duration=.5))
        assert len(finale)>=72 and min(finale)>0,finale
        await select(12)
    print("HTTP + WebSocket passed: single village, animated explode and animated lighting.")


if __name__=="__main__":
    asyncio.run(main())
