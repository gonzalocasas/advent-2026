"""Run from the handoff directory: python -m study [--view]."""
import argparse
from dataclasses import fields
import json
from pathlib import Path

from .model import Parameters, make_layout, reveal_order, serialize


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for field in fields(Parameters):
        if field.name == "gift": continue
        parser.add_argument("--"+field.name.replace("_","-"),type=float,default=field.default)
    parser.add_argument("--gift",type=float,nargs=3,default=(50,50,60),metavar=("WIDTH","DEPTH","HEIGHT"))
    parser.add_argument("--rows",type=int,help="Override rows in all variants; infeasible packing is rejected")
    parser.add_argument("--variant",choices=("all","street","clusters","terraces"),default="clusters")
    reveal = parser.add_mutually_exclusive_group()
    reveal.add_argument("--day-order",type=Path,help="JSON list of 24 house IDs in reveal order")
    reveal.add_argument("--reveal-seed",type=int,help="Generate an alternate reveal order from a repeatable seed")
    parser.add_argument("--output",type=Path,default=Path(__file__).resolve().parents[1]/"outputs")
    parser.add_argument("--view",action="store_true")
    parser.add_argument("--no-browser",action="store_true")
    parser.add_argument("--port",type=int,default=9001)
    args=parser.parse_args()
    if args.view and args.variant not in ("all","clusters"):
        parser.error("The viewer uses the final clusters layout")
    p=Parameters(**{f.name:tuple(args.gift) if f.name=="gift" else getattr(args,f.name) for f in fields(Parameters)})
    variants=("street","clusters","terraces") if args.variant=="all" else (args.variant,)
    try:
        order=json.loads(args.day_order.read_text()) if args.day_order else reveal_order(args.reveal_seed)
        if not isinstance(order,list):
            raise ValueError("Day order must be a JSON array of house IDs")
        layouts={v:make_layout(p,v,args.rows) for v in variants}
        data={v:serialize(items,p,v,order) for v,items in layouts.items()}
    except (ValueError,OSError) as error:
        parser.error(str(error))
    from .render import render_variants,render_prototype,render_clusters,render_lamp
    from .lamp import make_lamp
    from .prototype import export_prototype
    from .construction import render_construction
    if (p.width,p.depth)==(1097,291):
        render_construction(p,args.output/"base")
    render_variants(layouts,p,args.output)
    if "clusters" in layouts:
        render_clusters(layouts["clusters"],p,order,args.output/"clusters")
        if data["clusters"]["market_stall_xy_mm"] is not None:
            from .stall import export_stall
            export_stall(args.output/"clusters"/"market-stall")
        if data["clusters"]["public_square_paving_mm"] is not None:
            from .paving import export_paving
            export_paving(data["clusters"]["public_square_paving_mm"],args.output/"clusters"/"square-paving")
    for variant,value in data.items():
        (args.output/variant/"layout.json").write_text(json.dumps(value,indent=2)+"\n")
        print(variant,json.dumps(value["validation"]))
    items=layouts.get("clusters",next(iter(layouts.values())))
    h=next(h for h in items if h.id==1)
    out=args.output/"prototype"
    body,roof,_=export_prototype(h,p,out)
    render_prototype(body,roof,h,p,out)
    render_lamp(make_lamp(),out/"led-street-lamp")
    print(f"Study exported to {args.output.resolve()}")
    if args.view:
        from .viewer import create_app
        create_app(layouts["clusters"],p,order,args.port,args.output/"renders").start(show=not args.no_browser)


if __name__ == "__main__": main()
