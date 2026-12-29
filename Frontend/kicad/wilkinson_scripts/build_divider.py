"""Classic Wilkinson 1:2 footprint with round turns. Copper = the simulated outline (Frontend/emerge/wilkinson/designs.py, 'hairpin').

python build_divider.py [OUTPUT_FOLDER]      default: library/FunRad.pretty (KiCad closed)
Konnect writes pads and graphics. It cannot write a net tie, a rule area, the mask margin or the mask bridge attribute, so these lines are added here.
The part contains its 100 ohm resistor: pads 2 and 3 are the JLCPCB R_0402 pads. The origin is the middle of the
resistor, which lies horizontally at 0 degrees, so the JLCPCB placement file is right.
Input at the bottom (pad 1), outputs leave upwards from pads 2 (left) and 3 (right).
"""
import sys
from pathlib import Path
KICAD = Path(__file__).resolve().parents[1]
sys.path += [str(KICAD/'FrontendPCBCouponRevC_scripts'), str(KICAD.parent/'emerge')]
from konnect_client import K
from wilkinson.designs import DESIGNS, FINAL, LINE, PITCH, PAD_X, PAD_Y

d = DESIGNS['hairpin'](**FINAL); xr = d['xr']
turn = lambda p: (p[1], xr-p[0])                          # simulated x runs upwards on the board
xy = lambda p: dict(x=round(p[0], 4), y=round(p[1], 4))
arm_end = FINAL.get('xin', .3)
line = [(0, -LINE/2), (arm_end, -LINE/2), (arm_end, LINE/2), (0, LINE/2)]
copper = [[turn(p) for p in c] for c in [line, *d['polys']()]]
xs = [p[0] for c in copper for p in c]; low = max(p[1] for c in copper for p in c); high = -PAD_X/2
NAME = f'Wilkinson_1to2_5GHz8_{max(xs)-min(xs):.1f}x{low-high:.1f}mm'
FP = Path(sys.argv[1] if len(sys.argv) > 1 else KICAD/'library/FunRad.pretty')/f'{NAME}.kicad_mod'


def main():
    f = str(FP); k = K('library')
    pads = [dict(number='1', type='smd', shape='rect', x=0, y=round(xr-LINE/2, 4), width=LINE, height=LINE, layers=['F.Cu'])]
    pads += [dict(number=n, type='smd', shape='roundrect', roundrect_rratio=.25, x=s*PITCH/2, y=0, width=PAD_Y, height=PAD_X, layers=['F.Cu', 'F.Paste', 'F.Mask']) for n, s in (('2', -1), ('3', 1))]
    k.call('create_footprint', output=f, name=NAME, pads=pads, body_width=1.0, body_height=.5, courtyard_clearance=.25,
           description=f'Classic Wilkinson divider 1:2 for 5.8 GHz on FR-4, 0.21 mm above a closed L2 ground. Branches {d["arm_width"]:.2f} mm wide, {d["arm_length"]:.1f} mm long, round 180 degree turns, '
           f'{FINAL["gap"]:.2f} mm between the two halves of a branch. Contains its 100 ohm 0402 resistor between pads 2 and 3 (JLCPCB R_0402 pads, LCSC C25076). '
           'Pad 1 in, 2 and 3 out; 50 ohm tracks 0.37 mm, leaving pads 2 and 3 straight up. No solder mask on the branches; mask stays only as a solder dam around the resistor pads. Rule area: no copper pour on F.Cu beside the branches.')
    g = lambda layer, items, mode='replace': k.call('set_footprint_graphics', footprint_path=f, selector=dict(layer=layer), mode=mode, **({'graphics': items} if items else {}))
    g('F.Cu', [dict(type='poly', points=[xy(p) for p in c], stroke_width_mm=0, fill='solid') for c in copper])
    g('F.SilkS', None, 'delete')
    g('F.Fab', [dict(type='rect', start=xy((-.5, -.25)), end=xy((.5, .25)), stroke_width_mm=.1, fill='none')])        # the resistor body
    m = .25
    g('F.CrtYd', [dict(type='rect', start=xy((min(xs)-m, high-m)), end=xy((max(xs)+m, low+m)), stroke_width_mm=.05, fill='none')])
    # no solder mask on the branches; around the resistor pads a piece of mask stays, so that solder does not run along the branch
    o, dam = .3, PITCH/2+PAD_Y/2+.038+.15; bay = PAD_X/2+.038+.15
    l, r_, u, b = min(xs)-o, max(xs)+o, high-o, low+o
    g('F.Mask', [dict(type='poly', points=[xy(p) for p in ((l, u), (-dam, u), (-dam, bay), (dam, bay), (dam, u), (r_, u), (r_, b), (l, b))], stroke_width_mm=0, fill='solid')])
    k.call('set_footprint_metadata', footprint_path=f, tags=['RF', 'Wilkinson', 'divider', '5.8GHz', 'net-tie'], attributes=['smd'])
    k.call('set_footprint_models', footprint_path=f, mode='replace', models=[dict(path='${KICAD10_3RD_PARTY}/3dmodels/com_github_CDFER_JLCPCB-Kicad-Library/JLCPCB.3dshapes/R_0402.step')])
    k.close()
    t = FP.read_text(encoding='utf-8'); assert t.count('  (attr smd)\n') == 1 and 'net_tie' not in t
    t = t.replace('  (attr smd)\n', '  (solder_mask_margin 0.038)\n  (attr smd allow_soldermask_bridges)\n  (net_tie_pad_groups "1,2,3")\n')
    a = .65                                                # 3 board heights around the branches, so that a pour does not change them
    ys = [p[1] for c in copper[1:] for p in c]; top, bottom = min(ys)-a, max(ys)+a
    box = [(min(xs)-a, top), (max(xs)+a, top), (max(xs)+a, bottom), (min(xs)-a, bottom)]
    zone = ('  (zone (net 0) (net_name "") (layer "F.Cu") (name "Wilkinson, no pour") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25)\n'
            '    (keepout (tracks allowed) (vias allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))\n'
            '    (polygon (pts '+' '.join(f'(xy {x:.4f} {y:.4f})' for x, y in box)+')))\n')
    # reference and value beside the input track, not on the RF tracks
    import re
    t = re.sub(r'(fp_text reference "REF\*\*" )\(at [^)]*\)', rf'\1(at {-2.4:.1f} {low+1:.2f} 0)', t); t = re.sub(r'(fp_text value "[^"]*" )\(at [^)]*\)', rf'\1(at 0 {low+2.6:.2f} 0)', t)
    end = t.rstrip(); assert end.endswith(')'); FP.write_text(end[:-1].rstrip()+'\n'+zone+')\n', encoding='utf-8', newline='\n')
    print('written', FP, 'copper size', round(max(xs)-min(xs), 2), 'x', round(low-high, 2))


if __name__ == '__main__':
    main()
