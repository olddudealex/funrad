"""Comb coupler with over-etched fingers, as seen in the photos of revision B.

From Frontend/emerge, one run at a time (about 10-16 GB of memory):
.\\.venv-emerge3\\Scripts\\python.exe -m half_wave.comb_etched CASE ... [--mesh-level comb_coarse|comb|comb_fine]
Every finger loses the same amount on both long sides and at its tip; the tracks stay as drawn.
Copper and FR4 as in case 'rough4.5' of comb_roughness, whose results are the reference with drawn fingers.
"""
import argparse
import json
from pathlib import Path
import gmsh
import numpy as np
from emerge._emerge.geometry import GeoVolume
import emerge as em
from . import comb_geometry
from .comb_roughness import CASES as COPPER, MESHES, draw, prepare, solve

OUT = Path(__file__).parent/'results/comb_etched'
DRAWN_LAYOUT = comb_geometry.SOURCE
THICK, BODY = .035, .34             # copper thickness, inner edge of the wide track at the comb
# Finger width in mm at the bottom and at the top; 0.100 is drawn.
CASES = dict(drawn=(.100, .100), straight=(.075, .075), sloped=(.100, .075), straight65=(.065, .065))


def fingers(data):
    return [i for i, p in enumerate(data['polygons']) if len(p) == 4]


def shrink(poly, cut):
    """Narrow one finger by cut on both long sides and at its free tip."""
    p = np.array(poly)
    lo, hi = p.min(0), p.max(0)
    tip_up = hi[1] < BODY               # its root is in the lower track
    return [float(lo[0]+cut), float(lo[1]+(0 if tip_up else cut)), float(hi[0]-cut), float(hi[1]-(cut if tip_up else 0))], tip_up


def prism(profile, axis, start, length):
    """Extrude a closed profile [(across, z), ...] in mm along 'x' or 'y'."""
    occ = gmsh.model.occ
    place = (lambda c, z: (start, c, z)) if axis == 'x' else (lambda c, z: (c, start, z))
    pts = [occ.addPoint(*(np.array(place(c, z))*1e-3)) for c, z in profile]
    lines = [occ.addLine(a, b) for a, b in zip(pts, pts[1:]+pts[:1])]
    face = occ.addPlaneSurface([occ.addCurveLoop(lines)])
    d = (length*1e-3, 0, 0) if axis == 'x' else (0, length*1e-3, 0)
    tag = [t for dim, t in occ.extrude([(2, face)], *d) if dim == 3]
    occ.synchronize()
    return GeoVolume(tag, name='EtchWedge')


def wedges(box, tip_up, cut):
    """Three bodies that turn a straight finger into one that is narrower by cut per edge at the top."""
    x0, y0, x1, y1 = box
    out, high = .01, THICK+.01
    slope = cut*high/THICK
    side = lambda edge, s: [(edge, 0.), (edge+s*out, 0.), (edge+s*out, high), (edge-s*slope, high)]
    a, b = (-BODY, y1+out) if tip_up else (y0-out, BODY)
    tip, s = (y1, 1) if tip_up else (y0, -1)
    return [prism(side(x0, -1), 'y', a, b-a), prism(side(x1, 1), 'y', a, b-a), prism(side(tip, s), 'x', x0-out, x1-x0+2*out)]


def builder(case):
    bottom, top = CASES[case]

    def build(p, name, return_air=True):
        data = json.loads(DRAWN_LAYOUT.read_text())
        boxes = []
        for i in fingers(data):
            (x0, y0, x1, y1), up = shrink(data['polygons'][i], (.1-bottom)/2)
            data['polygons'][i] = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
            boxes.append(((x0, y0, x1, y1), up))
        OUT.mkdir(parents=True, exist_ok=True)
        layout = OUT/f'layout_{case}.json'
        layout.write_text(json.dumps(data))
        comb_geometry.SOURCE = layout
        try:
            model, metal, *rest = comb_geometry.build(p, name, return_air=return_air)
        finally:
            comb_geometry.SOURCE = DRAWN_LAYOUT
        if top < bottom:
            for box, up in boxes:
                for w in wedges(box, up, (bottom-top)/2):
                    priority = metal._priority
                    metal = em.geo.remove(metal, w).prio_set(priority)
        return (model, metal, *rest)
    return build


def copper_mm3(tags):
    return sum(gmsh.model.occ.getMass(3, t) for t in tags)*1e9


def check(case, level):
    """Mesh one case without solving; compare the copper removed with the exact value."""
    model, parts, faces, _ = prepare('comb', 'rough4.5', level, builder=builder(case))
    bottom, top = CASES[case]
    area = lambda w: w*(BODY+.24-(.1-w)/2)
    prismoid = (area(bottom)+4*area((bottom+top)/2)+area(top))/6
    volume = copper_mm3(parts['metal'].tags)
    z = np.array(gmsh.model.mesh.getNodes()[1]).reshape(-1, 3)
    print('CHECK', case, level, 'copper volume mm3 %.6f' % volume, 'expected loss %.6f' % (12*THICK*(area(.1)-prismoid)),
          'tetrahedra', sum(len(t) for t in gmsh.model.mesh.getElements(3)[1]), 'nodes', len(z), {k: len(v) for k, v in faces.items()}, flush=True)
    return model, parts, faces


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cases', nargs='+', choices=CASES)
    parser.add_argument('--mesh-level', default='comb', choices=MESHES)
    parser.add_argument('--frequencies', nargs='+', type=float, default=[5.725, 5.8, 5.875])
    parser.add_argument('--check', action='store_true', help='only build and mesh')
    parser.add_argument('--view', action='store_true', help='only show the model')
    args = parser.parse_args()
    for case in args.cases:
        if args.check or args.view:
            model, parts, faces = check(case, args.mesh_level)
            if args.view:
                draw(model, parts, faces, nickel=COPPER['rough4.5'][3])
                model.display.show()
            continue
        solve('comb', 'rough4.5', args.mesh_level, args.frequencies, name=f'{case}_{args.mesh_level}', out=OUT, builder=builder(case),
              note=dict(etched=case, finger_bottom_mm=CASES[case][0], finger_top_mm=CASES[case][1]))


if __name__ == '__main__':
    main()
