"""Plain half-wave coupler: two straight 0.37 mm tracks side by side, no comb. Rough copper and nickel, no lid.

From Frontend/emerge, one run at a time (up to about 16 GB of memory):
.\\.venv-emerge3\\Scripts\\python.exe -m half_wave.plain NAME --gap 0.40 --length 14.0 [--etch 0.0125] [--copper smooth4.5]
P1 input, P2 through, P3 isolated (next to the input), P4 coupled (far end). Every run is kept in results/plain/NAME.
--etch is the copper lost per edge in mm: tracks get narrower by twice that, the gap wider, the length stays.
"""
import argparse
import json
from pathlib import Path
import gmsh
from .comb_roughness import CASES, MESHES, draw, prepare, solve
from .geometry import DEFAULT, build

OUT = Path(__file__).parent/'results/plain'
HALF_BOARD = 8.                     # mm from the centre line to the open side


def builder(design):
    def make(p, name, return_air=True):
        p.update(design)
        p['side_margin'] = HALF_BOARD-p['feed_spacing']/2-p['width']/2
        return build(p, name, return_air=return_air)
    return make


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name')
    parser.add_argument('--gap', type=float, required=True)
    parser.add_argument('--length', type=float, required=True)
    parser.add_argument('--width', type=float, default=.37)
    parser.add_argument('--etch', type=float, default=0.)
    parser.add_argument('--er', type=float, help='another Dk than the 4.5 of the copper case')
    parser.add_argument('--feed-spacing', type=float, default=4.)
    parser.add_argument('--feed', type=float, default=1.5)
    parser.add_argument('--port-width', type=float, default=3.)
    parser.add_argument('--copper', default='rough4.5', choices=CASES)
    parser.add_argument('--mesh-level', default='wave_baseline', choices=MESHES)
    parser.add_argument('--frequencies', nargs='+', type=float, default=[5.725, 5.8, 5.875])
    parser.add_argument('--reason', default='', help='why this run was made; goes into the decision tree')
    parser.add_argument('--parent', help='name of the run this one follows')
    parser.add_argument('--outline', action='store_true', help='only save the copper outline for the drawing in the note')
    parser.add_argument('--check', action='store_true', help='only build and mesh')
    parser.add_argument('--view', action='store_true', help='only show the model')
    args = parser.parse_args()
    drawn = dict(width=args.width, gap=args.gap, length=args.length, feed=args.feed, feed_spacing=args.feed_spacing, port_width=args.port_width)
    design = dict(drawn, width=args.width-2*args.etch, gap=args.gap+2*args.etch)
    copper = args.copper
    if args.er:
        copper = f'{copper}_er{args.er:g}'
        CASES[copper] = (args.er, *CASES[args.copper][1:])
    if args.outline:
        info = builder(design)(dict(DEFAULT, conductivity=5.8e7, port_height=2.5, air=8.), args.name)[5]
        (OUT/f'outline_{args.name}.json').write_text(json.dumps(dict(polygons=info['polygons'], total_length=info['total_length'], drawn_mm=drawn))+'\n', encoding='utf-8')
        return
    if args.check or args.view:
        model, parts, faces, end = prepare('comb', copper, args.mesh_level, builder=builder(design))
        print('CHECK tetrahedra', sum(len(t) for t in gmsh.model.mesh.getElements(3)[1]), 'length', end, {k: len(v) for k, v in faces.items()}, flush=True)
        if args.view:
            draw(model, parts, faces, nickel=CASES[copper][3])
            model.display.show()
        return
    OUT.mkdir(parents=True, exist_ok=True)
    assert not (OUT/f'{args.name}.json').exists(), 'this name exists; every run keeps its own name'
    solve('comb', copper, args.mesh_level, args.frequencies, name=args.name, out=OUT, builder=builder(design),
          note=dict(design='plain half-wave', drawn_mm=drawn, etch_per_edge_mm=args.etch, solved_mm=design, reason=args.reason, parent=args.parent))


if __name__ == '__main__':
    main()
