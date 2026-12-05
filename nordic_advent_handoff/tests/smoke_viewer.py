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
        assert len(ui)==15 and {"Live calendar","Base underside"}<=buttons.keys(),ui
        assert not set(buttons).intersection({"Street","Terraces","Clusters"})
        slider=next(m["guid"] for m in ui if m.get("type")=="slider")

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
        await press("Explode houses")
        exploded=await receive(ws)
        assert sum(m.get("type")=="camera_position" for m in exploded)==1
        await press("Show LED trays")
        hidden=await receive(ws)
        assert sum(m.get("type")=="set_visibility" and m.get("visible") is False for m in hidden)==120
        await press("Overview")
        restored=await receive(ws)
        assert sum(m.get("type")=="set_visibility" and m.get("visible") is True for m in restored)==120
        await press("Base underside")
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
    print("HTTP + WebSocket passed: single village, exploded roofs, trays and animated lighting.")


if __name__=="__main__":
    asyncio.run(main())
