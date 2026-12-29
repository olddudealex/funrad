"""Library parts of coupon revision C, written through Konnect: the half-wave couplers, their symbol, the BWSMA launch.
python build_library.py          Also creates the two empty projects. Each part is its own footprint; nothing of the boards is in the library.
"""
import json
import math
from pathlib import Path
from konnect_client import K

KICAD = Path(__file__).resolve().parents[1]
LAUNCH = 'SMA_BWSMA-KE-P001_EdgeMount_Launch2026-12'
LIB = KICAD/'library'
FP = LIB/'FunRad.pretty'
SYM = str(LIB/'FunRad.kicad_sym')
OUTLINE = KICAD.parent/'emerge/half_wave/results/plain/outline_g43_L136.json'    # copper of the simulated coupler
COUPLERS = {13.6: 'FunRad_Coupler_5GHz8_HalfWave_L13.6', 14.0: 'FunRad_Coupler_5GHz8_HalfWave_L14.0'}
COUPLER_SYMBOL = 'DirCoupler_HalfWave'
PORT_Y = 3.                               # the 45 degree legs end here, 3 mm from the middle; the board track goes straight on
MASK = 1.5                                # bare laminate beside the copper


def project(board):
    """kicad_pro, kicad_sch and kicad_pcb of one board: Couplers or Lines."""
    name = f'FrontendPCBCouponRevC_{board}'
    return tuple(str(KICAD/name/f'{name}.{e}') for e in ('kicad_pro', 'kicad_sch', 'kicad_pcb'))


xy = lambda p: dict(x=round(p[0], 6), y=round(p[1], 6))


def coupler_copper(length):
    """Port x, drawn sizes and the two tracks, centred, y down as in KiCad: P1 left top, P2 right top, P3 left bottom, P4 right bottom.
    Coupled part and legs are the simulated ones; the simulated bend into the horizontal feed is left out."""
    d = json.loads(OUTLINE.read_text())
    drawn, total = d['drawn_mm'], d['total_length']
    w, gap = drawn['width'], drawn['gap']
    corner = lambda n: (n/2, n/2+w*math.tan(math.pi/8))              # outer and inner corner of the bend
    have = {(round(abs(x-total/2), 4), round(abs(y), 4)) for p in d['polygons'] for x, y in p}
    for x, y in zip(corner(drawn['length']), (gap/2+w, gap/2)):
        assert any(abs(x-a)+abs(y-b) < 2e-4 for a, b in have), 'not the simulated outline'
    out, inn = corner(length)
    px, e = inn+PORT_Y-gap/2-w/math.sqrt(2), w/2/math.sqrt(2)        # middle of the leg end; half of its width along x and y
    half = [(out, gap/2+w), (px-e, PORT_Y+e), (px+e, PORT_Y-e), (inn, gap/2)]
    track = half+[(-x, y) for x, y in half[::-1]]
    return px, drawn, [[(x, -y) for x, y in track], track]


def coupler(k, length, name):
    px, drawn, tracks = coupler_copper(length)
    f, w = str(FP/f'{name}.kicad_mod'), drawn['width']
    e = w/2/math.sqrt(2)                  # a square pad, turned by 45 degrees, fills the end of each leg
    size, top = 2*(px+e), PORT_Y+e
    pads = [dict(number=n, type='smd', shape='rect', x=round(sx*(px-e), 6), y=round(sy*(PORT_Y-e), 6), width=w, height=w, rotation=45, layers=['F.Cu'])
            for n, sx, sy in (('1', -1, -1), ('2', 1, -1), ('3', -1, 1), ('4', 1, 1))]
    k.call('create_footprint', output=f, name=name, pads=pads, body_width=round(size, 4), body_height=round(2*top, 4), courtyard_clearance=2,
           description=f'Half-wave directional coupler for 5.8 GHz on FR-4, 0.21 mm above a closed L2 ground. Track {w:g} mm, gap {drawn["gap"]:g} mm, coupled length {length:g} mm. '
           'Pads: 1 in, 2 through, 3 isolated (beside the input), 4 coupled (far end). Copper of the simulated outline, no solder mask on it. '
           'Net ties needed in the footprint properties: 1,2 and 3,4.')
    k.call('set_footprint_graphics', footprint_path=f, selector=dict(layer='F.SilkS'), mode='delete')
    k.call('set_footprint_graphics', footprint_path=f, selector=dict(layer='F.Cu'), mode='replace',
           graphics=[dict(type='poly', points=[xy(q) for q in t], stroke_width_mm=0, fill='solid') for t in tracks])
    k.call('set_footprint_graphics', footprint_path=f, selector=dict(layer='F.Mask'), mode='replace',
           graphics=[dict(type='rect', start=xy((-size/2, -top-MASK)), end=xy((size/2, top+MASK)), stroke_width_mm=0, fill='solid')])
    k.call('set_footprint_metadata', footprint_path=f, attributes=['smd', 'exclude_from_pos_files', 'exclude_from_bom'],
           tags=['RF', 'directional coupler', '5.8GHz', 'half-wave', 'net-tie'])
    print(name, f'{size:.2f} x {2*top:.2f} mm')


def launch(k):
    """Board edge at local x = +2.68, like the revision B footprint."""
    import layout as L
    f = str(FP/f'{LAUNCH}.kicad_mod')
    pad = lambda n, t, s, x, y, w, h, **a: dict(number=n, type=t, shape=s, x=round(x, 4), y=round(y, 4), width=round(w, 4), height=round(h, 4), **a)
    pads = [pad('1', 'smd', 'rect', 0, 0, 4.8, 1.2, layers=['F.Cu', 'F.Mask', 'F.Paste'])]
    a, b, c, d = L.WING
    for s in (-1, 1):
        pads += [pad('2', 'smd', 'rect', L.PAD_X-(a+b)/2, s*(c+d)/2, b-a, d-c, layers=['F.Cu'])]
        pads += [pad('2', 'smd', 'rect', 0, s*2.55, 4.8, 1.2, layers=[q+'.Cu', q+'.Mask', q+'.Paste']) for q in 'FB']
        pads += [pad('2', 'thru_hole', 'circle', x, s*2.55, .6, .6, drill=.3, layers=['*.Cu']) for x in (-1.6, 0, 1.6)]
        pads += [pad('2', 'thru_hole', 'circle', L.PAD_X-x, s*1.45, .6, .6, drill=.3, layers=['*.Cu']) for x in (.68+j*5.2/6 for j in range(7))]
    k.call('create_footprint', output=f, name=LAUNCH, pads=pads, body_width=9.65, body_height=6.5, courtyard_clearance=.25,
           description='BAT Wireless BWSMA-KE-P001 SMA jack, edge mount for 1.6 mm board, LCSC C496550. Board edge at x=2.68 mm. '
           'Launch simulated on 2026-12-26 (Coupon report 13): top ground 0.5 mm from the pad, 7 added vias per side. '
           'NOT part of this footprint, draw it on the board: In1.Cu (L2) opening 2.0 x 5.65 mm from the board edge under the pad '
           '(x=-3.25..2.68, y=-1..1), and the F.Cu taper from the 1.2 mm pad at x=-2.4 to the 0.37 mm track at x=-3.595. L3 and bottom stay closed.')
    for layer in ('F.SilkS', 'F.CrtYd'):
        k.call('set_footprint_graphics', footprint_path=f, selector=dict(layer=layer), mode='delete')
    line = lambda *p: [dict(type='line', start=xy(q), end=xy(r), stroke_width_mm=.12) for q, r in zip(p, p[1:])]
    k.call('set_footprint_graphics', footprint_path=f, selector=dict(layer='F.Fab'), mode='replace',
           graphics=line((2.68, -3.25), (4.23, -3.25), (4.23, 3.25), (2.68, 3.25), (2.68, -3.25))+line((4.23, -2.69), (11.91, -2.69), (11.91, 2.69), (4.23, 2.69)))
    k.call('set_footprint_metadata', footprint_path=f, attributes=['smd', 'allow_missing_courtyard'], tags=['SMA', 'RF', 'edge', 'BWSMA', 'C496550', 'launch', 'RevC'])
    k.call('set_footprint_models', footprint_path=f, mode='replace', models=[dict(
        path='${KIPRJMOD}/../library/FunRad.3dshapes/SMA_BWSMA-KE-P001_EdgeMount.wrl', offset=dict(x=-1.74, y=0, z=1.05),
        scale=dict(x=1, y=1, z=1), rotate=dict(x=0, y=90, z=-180))])


def symbol(k):
    """1 in, 2 through, 3 isolated, 4 coupled. Once only: create_symbol does not replace a symbol."""
    pins = [dict(number=n, name=t, type='passive', x=x, y=y, angle=a, length=2.54) for n, t, x, y, a in
            (('1', 'In', -12.7, 2.54, 0), ('2', 'Thru', 12.7, 2.54, 180), ('3', 'Isolated', -12.7, -2.54, 0), ('4', 'Coupled', 12.7, -2.54, 180))]
    k.call('create_symbol', library_path=SYM, name=COUPLER_SYMBOL, reference_prefix='PD', pins=pins,
           graphics=[dict(type='rect', start=dict(x=-10.16, y=3.81), end=dict(x=10.16, y=-3.81), stroke_width_mm=0, fill='none')])


if __name__ == '__main__':
    k = K('library', 'pcb_board', 'project', 'verification')
    for length, name in COUPLERS.items():          # existing parts stay as they are: their net ties are set by hand
        if not (FP/f'{name}.kicad_mod').exists():
            coupler(k, length, name)
    if not (FP/f'{LAUNCH}.kicad_mod').exists():
        launch(k)
    if COUPLER_SYMBOL not in Path(SYM).read_text(encoding='utf-8'):
        symbol(k)
    for board in ('Couplers', 'Lines'):
        pro, _, pcb = project(board)
        if Path(pro).exists():
            continue
        k.call('create_project', path=str(Path(pro).parent), name=Path(pro).stem)
        k.call('register_symbol_library', library_path=SYM, nickname='Frontend', project=pro)
        k.call('register_footprint_library', library_path=str(FP), nickname='Frontend', project=pro)
        for layer in ('In1.Cu', 'In2.Cu'):
            k.call('add_layer', board=pcb, layer_name=layer)
        k.call('set_design_rules', board=pcb, min_clearance=.15, min_hole_to_hole=.25, min_trace_width=.2, min_via_drill=.3, min_via_size=.5)
    k.close()
