"""Board of revision C through Konnect, with the empty board open in KiCad.  python build_board.py Couplers|Lines
Outline, parts from the schematic, tracks, vias, ground and taper zones, solder mask zones, texts. Everything comes from layout.py.
"""
import sys
import time
import layout as L
from build_library import project
from konnect_client import K

L.use(sys.argv[1])
_, SCH, PCB = project(sys.argv[1])
OX, OY = L.ORIGIN
X, Y = (lambda v: round(OX+v, 5)), (lambda v: round(OY+v, 5))


def outline(k):
    k.call('add_board_outline', board=PCB, x1=X(0), y1=Y(0), x2=X(L.WIDTH), y2=Y(L.HEIGHT), corner_radius=0)
    for x0, y0, x1, y1 in L.WINDOWS:
        k.call('add_board_outline', board=PCB, x1=X(x0), y1=Y(y0), x2=X(x1), y2=Y(y1), corner_radius=L.R)


def parts(k):
    plan = k.call('update_pcb_from_schematic', schematic=SCH, board=PCB, dry_run=True)
    print('sync', {q: plan.get(q) for q in ('status', 'coverage', 'diagnostics')}, flush=True)
    k.call('update_pcb_from_schematic', schematic=SCH, board=PCB, dry_run=False, expected_plan_revision=plan['plan_revision'])
    for s in L.STRUCTURES:
        for ref, x, y, side, _ in s['ports']:
            k.call('move_component', board=PCB, reference=ref, x=X(x+side*L.PAD_X), y=Y(y))
            if side > 0:
                k.call('rotate_component', board=PCB, reference=ref, rotation=180)
        if 'coupler' in s:
            ref, x, y, _, _ = s['coupler']
            k.call('move_component', board=PCB, reference=ref, x=X(x), y=Y(y))
        if s.get('resistor'):
            k.call('move_component', board=PCB, reference=s['resistor'], x=X(L.WIDTH-L.R_X), y=Y(s['ports'][0][2]))
            k.call('rotate_component', board=PCB, reference=s['resistor'], rotation=180)


def copper(k):
    for s in L.STRUCTURES:
        for net, t in s['tracks']:
            for p, q in zip(t, t[1:]):
                k.call('route_trace', board=PCB, net_name='/'+net, layer='F.Cu', x1=X(p[0]), y1=Y(p[1]), x2=X(q[0]), y2=Y(q[1]), width=L.W)
    for x, y in L.vias():
        k.call('add_via', board=PCB, net_name='/GND', x=X(x), y=Y(y), drill=.3, pad_size=.6)
    print('tracks and vias done', flush=True)


def areas(k):
    for i, (net, layer, p) in enumerate(L.zones()):
        k.call('add_zone', board=PCB, net_name='/'+net, layer=layer, points=[dict(x=X(u), y=Y(v)) for u, v in p], clearance=.2, min_width=.1, pad_connection='solid', name=f'{net}_{layer}_{i}')
    for i, p in enumerate(L.masks()):
        k.call('add_zone', board=PCB, net_name='', layer='F.Mask', points=[dict(x=X(u), y=Y(v)) for u, v in p], clearance=0, min_width=.1, name=f'bare_{i}')
    print('zones done', flush=True)


def texts(k):
    for t, x, y, layer, size in L.texts():
        k.call('add_board_text', board=PCB, text=t, x=X(x), y=Y(y), layer=layer, size=size)


if __name__ == '__main__':
    k = K('pcb_board', 'pcb_components', 'pcb_routing', 'pcb_export', 'sch_export', 'verification')
    for _ in range(40):                    # KiCad needs a moment after its start
        have = k.call('get_component_list', board=PCB, check=False)
        if isinstance(have, dict) and 'components' in have:
            break
        time.sleep(1)
    have = k.call('get_component_list', board=PCB)
    assert not (have.get('components') if isinstance(have, dict) else have), 'the board is not empty'
    t = time.time()
    outline(k); parts(k); copper(k); areas(k); texts(k)
    print(k.call('save_project')); print(round(time.time()-t), 's')
    k.close()
