"""Geometry of coupon revision C: two boards, Couplers and Lines. No connector faces another one. mm, board corner at (0, 0).

`python layout.py` prints the structures, checks distances and draws layout_<board>.png. build_board.py places everything through Konnect.
Other scripts choose the board with use('Couplers') or use('Lines').
Launch: distances are counted from the board edge into the board, as in the EMerge model (coupon_10mm/connector_model.py).
"""
import math
from build_library import MASK, PORT_Y, coupler_copper

ORIGIN = (50., 50.)                       # board corner on the KiCad sheet
R = 1.                                    # router radius in the window corners
W = .37                                   # track
EDGE = .28                                # copper to board edge
PAD0, PAD1, TAPER, PAD_X = .28, 5.08, 6.275, 2.68      # pad start, pad end, end of taper, pad centre
WING = (.28, 6.27, 1.10, 3.15)            # top ground: x from..to, y from..to
FENCE = 2.55                              # ground vias beside a track
VIA0 = WING[1]+.3+.27                     # first via after a launch: no slit under 0.25 mm to the top ground
OPENING = dict(A=(2.0, 5.65), B=(2.0, 5.50), C=(1.85, 5.65))     # L2: width, length from the pad start
PITCH = 14.                               # connector pitch of a coupler
R_X = 8.21                                # resistor centre from the board edge
STUB = PAD_X+7.4                          # the short plane, 7.4 mm after the pad centre
T = math.tan(math.radians(22.5))


def line(name, launch, x0, x1, y, refs, net):
    return dict(name=name, launch=launch, ports=[(refs[0], x0, y, 1, net), (refs[1], x1, y, -1, net)],
                tracks=[(net, [(x0+PAD_X, y), (x1-PAD_X, y)])], label=((x0+x1)/2, y+3.6 if y < 5 else y-4.7))


def coupler(name, length, part, x1, yc, refs, tag):
    px, _, _ = coupler_copper(length)
    near, far, end = PORT_Y, PITCH/2, x1/2-px        # end: the coupler port, from the board edge
    a = end-(far-near)                    # start of the 45 degree bend
    tracks, ports = [], []
    for ref, sx, sy, pin in zip(refs, (-1, 1, -1, 1), (-1, -1, 1, 1), ('IN', 'THRU', 'ISO', 'CPL')):
        x = lambda u: u if sx < 0 else x1-u
        net = f'{tag}_{pin}'
        ports.append((ref, x(0), yc+sy*far, -sx, net))
        tracks.append((net, [(x(PAD_X), yc+sy*far), (x(a), yc+sy*far), (x(end), yc+sy*near)]))
    return dict(name=name, launch='A', ports=ports, tracks=tracks, coupler=(part, x1/2, yc, 2*px, length), label=(x1/2, yc+6.4), nets=[p[4] for p in ports])


def stub(name, y, ref, resistor=None):
    net = 'LOAD' if resistor else 'GND'
    end = WIDTH-(R_X-.51 if resistor else STUB)
    return dict(name=name, launch='A', ports=[(ref, WIDTH, y, -1, net)], tracks=[(net, [(WIDTH-PAD_X, y), (end, y)])], resistor=resistor, stub=True, label=(WIDTH-6.5, y+4.95))


def couplers():
    """All connectors on the outer edges, no windows."""
    return (44., 52., [], lambda: [
        coupler('COUPLER 13.6 *', 13.6, 'PD1', 44., 12, ('J1', 'J2', 'J3', 'J4'), 'C136'),
        coupler('COUPLER 14.0', 14.0, 'PD2', 44., 39, ('J5', 'J6', 'J7', 'J8'), 'C140')],
        [('rev C couplers 2026-12', 22, 49.4), ('* = solder first', 22, 25.5)], [])


def lines():
    """The inner connectors look into windows; on the other side there is only the board edge. The 89.5 mm line sets the width."""
    return (99.66, 89., [(20.16, 9., 87., 45.), (27.16, 49., 87., 85.)], lambda: [
        line('LONG 89.5 mm', 'A', 0, WIDTH, 4, ('J14', 'J15'), 'LONG'),
        line('A 10 mm *', 'A', 0, 20.16, 15, ('J1', 'J2'), 'A10'),
        line('B 10 mm', 'B', 0, 20.16, 27, ('J6', 'J7'), 'B10'),
        line('C 10 mm', 'C', 0, 20.16, 39, ('J10', 'J11'), 'C10'),
        line('A 17 mm *', 'A', 0, 27.16, 55, ('J3', 'J4'), 'A17'),
        line('B 17 mm', 'B', 0, 27.16, 67, ('J8', 'J9'), 'B17'),
        line('C 17 mm', 'C', 0, 27.16, 79, ('J12', 'J13'), 'C17'),
        stub('SHORT *', 27, 'J5'),
        stub('50 OHM', 67, 'J16', 'R1')],
        [('rev C lines 2026-12', 13.5, 86.6), ('* = solder first', 50, 87)], [(59.7, 44., 60.3, 50.), (67.7, 84., 68.3, 90.)])


BOARDS = dict(Couplers=couplers, Lines=lines)


def use(name):
    """Make one board current. CUTS: 0.6 mm cuts in the L2 ground, in the narrow webs beside the windows, far from every track."""
    global WIDTH, HEIGHT, WINDOWS, STRUCTURES, NOTES, CUTS
    WIDTH, HEIGHT, WINDOWS, build, NOTES, CUTS = BOARDS[name]()
    STRUCTURES = build()


def distance(p, a, b):
    l2 = (b[0]-a[0])**2+(b[1]-a[1])**2
    t = max(0, min(1, ((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/l2)) if l2 else 0
    return math.dist(p, (a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1])))


def texts():
    """(text, x, y, layer, size)"""
    out = [(s['name'], *s['label'], 'F.SilkS', 1) for s in STRUCTURES]
    for s in STRUCTURES:
        if 'coupler' in s:
            _, xc, yc, _, _ = s['coupler']
            for (ref, x, y, side, net), pin in zip(s['ports'], ('IN', 'THRU', 'ISO', 'CPL')):
                out.append((pin, x+side*6.2, yc+(-2 if y < yc else 2), 'F.SilkS', 1))      # beside the launch, not on bare laminate
    return out+[(*n, 'F.SilkS', 1) for n in NOTES]


def text_box(t):
    w = len(t[0])*t[4]*.95
    return t[1]-w/2, t[2]-.65*t[4], t[1]+w/2, t[2]+.65*t[4]


def courtyards():
    out = []
    for s in STRUCTURES:
        if 'coupler' in s:
            _, xc, yc, size, _ = s['coupler']
            out.append((xc-size/2-.3, yc-5.5, xc+size/2+.3, yc+5.5))
    return out


def free(p, others, near=1.2):
    """A ground via at p disturbs nothing: board edges, tracks, launches, couplers, texts, other vias."""
    x, y = p
    inside = lambda b, m: b[0]-m < x < b[2]+m and b[1]-m < y < b[3]+m
    if not (.8 < x < WIDTH-.8 and .8 < y < HEIGHT-.8) or any(inside(w, .8) for w in WINDOWS) or any(inside(c, .3) for c in courtyards()):
        return False
    if any(inside(text_box(t), .35) for t in texts()):
        return False
    for s in STRUCTURES:
        if any(distance(p, a, b) < FENCE-.01 for _, t in s['tracks'] for a, b in zip(t, t[1:])):
            return False
        if any(0 <= side*(x-px) < VIA0-.001 and abs(y-py) < 3.75 for _, px, py, side, _ in s['ports']):
            return False
    return all(math.dist(p, q) >= near for q in others)


def vias():
    out = []
    def add(points, near=1.2):
        for p in points:
            if free(p, out, near):
                out.append(p)
    for s in STRUCTURES:                   # the short and the resistor need ground vias close to the track end
        if 'stub' in s:
            y, e = s['ports'][0][2], WIDTH-STUB if not s['resistor'] else WIDTH-R_X-.51
            if s['resistor']:
                out += [(e, y+q*(.85+.8*i)) for q in (-1, 1) for i in (0, 1)]+[(e-1.1, y+.8*i) for i in (-2, -1, 0, 1, 2)]
            else:
                out += [(e-.35, y+.8*i) for i in (-2, -1, 0, 1, 2)]+[(e-1.15, y+.8*i) for i in (-1.5, -.5, .5, 1.5)]
            add([(WIDTH-u, y+q*FENCE) for u in (VIA0, VIA0+2.2) for q in (-1, 1)])
    for s in STRUCTURES:
        if 'coupler' in s:
            for _, t in s['tracks']:
                d = 1 if t[1][0] > t[0][0] else -1
                sy = 1 if t[1][1] > t[2][1] else -1
                for side in (1, -1):
                    p = [(t[0][0]+d*(VIA0-PAD_X), t[0][1]+side*FENCE), (t[1][0]+d*side*sy*FENCE*T, t[1][1]+side*FENCE), (t[2][0]+d*side*sy*FENCE/2**.5, t[2][1]+side*FENCE/2**.5)]
                    for a, b in zip(p, p[1:]):
                        if d*(b[0]-a[0]) <= 0:
                            continue
                        m = max(1, math.ceil(math.dist(a, b)/2.4))
                        add([(a[0]+(b[0]-a[0])*i/m, a[1]+(b[1]-a[1])*i/m) for i in range(m+1)], 1.6)
            _, xc, yc, size, _ = s['coupler']
            add([(xc-size/2+size*i/9, yc+q*5.9) for i in range(10) for q in (-1, 1)], 1.6)
        elif 'stub' not in s:
            (x0, y), (x1, _) = s['tracks'][0][1]
            a, b = x0-PAD_X+VIA0, x1+PAD_X-VIA0
            m = math.ceil((b-a)/2.5)
            add([(a+(b-a)*i/m, y+q*FENCE) for i in range(m+1) for q in (-1, 1)])
    add([(2+i*4, 2+j*4) for i in range(25) for j in range(25)], 3)          # ties the three grounds together elsewhere
    return out


def l2_ground():
    """Outline of the L2 ground: the board without the windows and without the opening under every launch, as one closed line."""
    holes = [(w[0]-EDGE, w[1]-EDGE, w[2]+EDGE, w[3]+EDGE) for w in WINDOWS]
    holes += CUTS
    for s in STRUCTURES:
        width, length = OPENING[s['launch']]
        holes += [(min(x-side, x+side*(PAD0+length)), y-width/2, max(x-side, x+side*(PAD0+length)), y+width/2) for _, x, y, side, _ in s['ports']]
    box = (EDGE, EDGE, WIDTH-EDGE, HEIGHT-EDGE)
    key = lambda v: round(v, 6)
    clip = [(max(h[0], box[0]), max(h[1], box[1]), min(h[2], box[2]), min(h[3], box[3])) for h in holes]
    xs, ys = sorted({key(v) for r in clip+[box] for v in (r[0], r[2])}), sorted({key(v) for r in clip+[box] for v in (r[1], r[3])})
    full = {(i, j) for i in range(len(xs)-1) for j in range(len(ys)-1)
            if not any(r[0] < (xs[i]+xs[i+1])/2 < r[2] and r[1] < (ys[j]+ys[j+1])/2 < r[3] for r in clip)}
    edges = set()
    for i, j in full:
        q = [(xs[i], ys[j]), (xs[i+1], ys[j]), (xs[i+1], ys[j+1]), (xs[i], ys[j+1])]
        for u, v in zip(q, q[1:]+q[:1]):
            edges.discard((v, u)) if (v, u) in edges else edges.add((u, v))
    after = dict(edges); assert len(after) == len(edges)
    start = min(after); loop = [start]
    while (n := after.pop(loop[-1])) != start:
        loop.append(n)
    assert not after, 'the L2 ground is not one closed line'
    n = len(loop)
    return [p for k, p in enumerate(loop) if not (loop[k-1][0] == p[0] == loop[(k+1) % n][0] or loop[k-1][1] == p[1] == loop[(k+1) % n][1])]


def zones():
    """(net, layer, points)"""
    a, b, c, d = EDGE, EDGE, WIDTH-EDGE, HEIGHT-EDGE
    rect = [(a, b), (c, b), (c, d), (a, d)]
    out = [('GND', 'In1.Cu', l2_ground()), ('GND', 'In2.Cu', rect), ('GND', 'B.Cu', rect)]
    for s in STRUCTURES:
        for _, x, y, side, net in s['ports']:
            out.append((net, 'F.Cu', [(x+side*u, y+v) for u, v in ((PAD1-.6, .6), (PAD1, .6), (TAPER, W/2), (TAPER+.15, W/2),
                                                                   (TAPER+.15, -W/2), (TAPER, -W/2), (PAD1, -.6), (PAD1-.6, -.6))]))
        if 'stub' in s:
            y, r = s['ports'][0][2], WIDTH-STUB if not s['resistor'] else WIDTH-R_X-.51+.27
            left = WIDTH-STUB-1.9
            out.append(('GND', 'F.Cu', [(left, y-3.15), (r, y-3.15), (r, y+3.15), (left, y+3.15)]))
    return out


def masks():
    """Solder mask openings on the board: pad, taper and track stay bare; the couplers bring their own opening.
    0.25 mm of mask stays between the opening at the taper and the top ground."""
    h, m, out = WING[2]-.25, MASK, []
    for s in STRUCTURES:
        if 'coupler' in s:
            for (_, x, y, side, _), (_, t) in zip(s['ports'], s['tracks']):
                sy = 1 if t[1][1] > t[2][1] else -1
                k = m*T*sy
                X = lambda u: x+side*u
                bend, q = side*(t[1][0]-x), m/2**.5
                end, y2 = side*(t[2][0]-x)+q, t[2][1]-sy*q         # 1.5 mm into the opening of the coupler
                up = [(PAD1-.1, h), (TAPER+.25, h), (TAPER+.25, m), (bend+k, m)]
                lo = [(PAD1-.1, -h), (TAPER+.25, -h), (TAPER+.25, -m), (bend-k, -m)]
                out.append([(X(u), y+v) for u, v in up]+[(X(end+sy*q), y2+q), (X(end-sy*q), y2-q)]+[(X(u), y+v) for u, v in lo[::-1]])
        elif 'stub' in s:
            _, x, y, side, _ = s['ports'][0]
            e = STUB if not s['resistor'] else R_X-.98      # 0.15 mm of mask stays beside the resistor pad
            out.append([(x-u, y+v) for u, v in ((PAD1-.1, h), (TAPER+.25, h), (TAPER+.25, m), (e, m), (e, -m), (TAPER+.25, -m), (TAPER+.25, -h), (PAD1-.1, -h))])
        else:
            (_, x0, y, _, _), (_, x1, _, _, _) = s['ports']
            half = [(PAD1-.1, h), (TAPER+.25, h), (TAPER+.25, m)]
            out.append([(x0+u, y+v) for u, v in half]+[(x1-u, y+v) for u, v in half[::-1]]+[(x1-u, y-v) for u, v in half]+[(x0+u, y-v) for u, v in half[::-1]])
    return out


def check():
    """Texts stay on solder mask and away from pads; every ground via keeps its distances."""
    import matplotlib.path as mp
    import numpy as np
    bare = [mp.Path(p) for p in masks()]+[mp.Path([(a, b+.8), (c, b+.8), (c, d-.8), (a, d-.8)]) for a, b, c, d in courtyards()]
    for t in texts():
        a, b, c, d = text_box(t)
        assert a > .3 and b > .3 and c < WIDTH-.3 and d < HEIGHT-.3, t
        q = np.array([(x, y) for x in np.arange(a, c+.05, .1) for y in np.arange(b, d+.05, .1)])
        for m in bare:
            assert not m.contains_points(q, radius=.15).any() and not m.contains_points(q, radius=-.15).any(), ('text on bare laminate', t)
        for w in WINDOWS:
            assert not (w[0]-.4 < c and a < w[2]+.4 and w[1]-.4 < d and b < w[3]+.4), ('text over a window', t)
        for s in STRUCTURES:
            for _, x, y, side, _ in s['ports']:
                px0, px1 = sorted((x, x+side*PAD1))
                gap = math.hypot(max(px0-c, a-px1, 0), max(y-WING[3]-d, b-y-WING[3], 0))
                assert gap >= 1.1, ('text close to a pad', t, gap)
    v = vias()
    near = min(math.dist(p, q) for i, p in enumerate(v) for q in v[:i])
    pads = [(x+side*(PAD_X+u), y+q*w) for s in STRUCTURES for _, x, y, side, _ in s['ports'] for q in (-1, 1)
            for w, row in ((2.55, (-1.6, 0, 1.6)), (1.45, [-2+k*5.2/6 for k in range(7)])) for u in row]
    print(f'smallest via pitch {near:.2f} mm, to a launch via {min(math.dist(p, q) for p in v for q in pads):.2f} mm')


def draw(name):
    check()
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    v = vias()
    print(f'board {name} {WIDTH} x {HEIGHT} mm, {len(v)} ground vias besides the launches, L2 outline {len(l2_ground())} points')
    for s in STRUCTURES:
        print(f"{s['name']:16}", [(p[0], round(p[1], 2), p[2]) for p in s['ports']], [round(sum(math.dist(a, b) for a, b in zip(t, t[1:])), 3) for _, t in s['tracks']],
              'bend from the edge' if 'coupler' in s else '', round(s['tracks'][0][1][1][0], 3) if 'coupler' in s else '')
    fig, ax = plt.subplots(figsize=((WIDTH+22)/8, (HEIGHT+4)/8))
    ax.add_patch(plt.Rectangle((0, 0), WIDTH, HEIGHT, fc='#f4f1e6', ec='k'))
    for net, layer, p in zones():
        if layer in ('In1.Cu', 'F.Cu'):
            ax.fill(*zip(*p), color='#cfe0cf' if layer == 'In1.Cu' else '#d9a441', zorder=1 if layer == 'In1.Cu' else 3, lw=0)
    for x0, y0, x1, y1 in WINDOWS:
        ax.add_patch(plt.Rectangle((x0, y0), x1-x0, y1-y0, fc='w', ec='k', zorder=2))
    for p in masks():
        ax.fill(*zip(*p), color='#5577cc', alpha=.3, zorder=2.5, lw=0)
    for s in STRUCTURES:
        for _, t in s['tracks']:
            ax.plot(*zip(*t), color='#c07010', lw=2.5, zorder=4)
        if 'coupler' in s:
            _, xc, yc, size, length = s['coupler']
            for t in coupler_copper(length)[2]:
                ax.fill([xc+a for a, _ in t], [yc+b for _, b in t], color='#a03030', zorder=4)
        for ref, x, y, q, _ in s['ports']:
            ax.add_patch(plt.Rectangle((min(x+q*PAD0, x+q*PAD1), y-.6), PAD1-PAD0, 1.2, color='#d9a441', zorder=3))
            for g in (-1, 1):
                ax.add_patch(plt.Rectangle((min(x+q*WING[0], x+q*WING[1]), min(y+g*WING[2], y+g*WING[3])), WING[1]-WING[0], WING[3]-WING[2], color='#a98bd0', zorder=3))
            ax.add_patch(plt.Rectangle((min(x-q*9.23, x), y-3.25), 9.23, 6.5, fc='none', ec='#999', zorder=3)); ax.text(x-q*5, y, ref, ha='center', va='center', fontsize=8)
    for p in v:
        ax.add_patch(plt.Circle(p, .3, color='#444', zorder=5))
    for t in texts():
        ax.text(t[1], t[2], t[0], ha='center', va='center', fontsize=7, zorder=6)
    ax.set(aspect='equal', xlim=(-11, WIDTH+11), ylim=(HEIGHT+2, -2)); fig.tight_layout(); fig.savefig(f'layout_{name}.png', dpi=80)


if __name__ == '__main__':
    for name in BOARDS:
        use(name); draw(name)
