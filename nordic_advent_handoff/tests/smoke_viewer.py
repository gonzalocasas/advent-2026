"""Optional live transport check: start `python -m study --view` first."""
import asyncio
import json
from collections import Counter
from urllib.request import urlopen

import compas_pb
from websockets.asyncio.client import connect


def decode(frame):
    if frame[:1] != b"\x00": return [compas_pb.pb_load_bts(frame)]
    messages=[]; offset=1
    while offset<len(frame):
        size=int.from_bytes(frame[offset:offset+4],"little"); offset+=4
        messages.append(compas_pb.pb_load_bts(frame[offset:offset+size])); offset+=size
    return messages


async def receive(ws):
    messages=decode(await asyncio.wait_for(ws.recv(),5))
    while True:
        try: messages.extend(decode(await asyncio.wait_for(ws.recv(),.2)))
        except asyncio.TimeoutError: return messages


async def main():
    with urlopen("http://127.0.0.1:9001/scene-generation",timeout=5) as response:
        generation=response.read()
        assert len(generation)==32
        assert response.headers["Cache-Control"]=="no-store"
    with urlopen("http://127.0.0.1:9001",timeout=5) as response:
        assert response.status==200
        html=response.read()
        assert b'<meta name="village-scene" content="'+generation+b'">' in html
        assert b'<script defer src="/reload-scene.js"></script>' in html
    async with connect("ws://127.0.0.1:9001/ws?workspace=main") as ws:
        messages=await receive(ws)
        ui=[m for m in messages if isinstance(m,dict) and m.get("dispatch")=="ui"]
        assert len(ui)==11,ui
        assert any(m.get("text")=="Render in Blender" for m in ui)
        slider=next(m for m in ui if m.get("type")=="slider")
        for day in (0,1,12,24):
            await ws.send(json.dumps({"dispatch":"ui_callback","action":slider["guid"],"value":day}))
            changed=await receive(ws)
            materials=[m for m in changed if isinstance(m,dict) and m.get("dispatch")=="material"]
            counts=Counter(m.get("emissive_intensity",0) for m in materials)
            expected=Counter({0.0:(24-day)*5})
            if day: expected.update({.25:(day-1)*5,1.0:5})
            assert counts==+expected,(day,counts,expected)
        for name in ("Street","Terraces","Clusters"):
            button=next(m for m in ui if m.get("text")==name)
            await ws.send(json.dumps({"dispatch":"ui_callback","action":button["guid"]}))
            changed=await receive(ws)
            visibility=[m for m in changed if isinstance(m,dict) and m.get("type")=="set_visibility"]
            assert len(visibility)>268,len(visibility)
            assert sum(bool(m["visible"]) for m in visibility)==(len(visibility)-192 if name=="Clusters" else 96)
        await ws.send(json.dumps({"dispatch":"ui_callback","action":slider["guid"],"value":12}))
        await receive(ws)
    print("HTTP + WebSocket passed: 11 controls, all three layouts, days 0/1/12/24. Restored clusters/day 12.")


if __name__=="__main__": asyncio.run(main())
