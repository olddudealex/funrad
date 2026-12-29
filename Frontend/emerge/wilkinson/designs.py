"""Wilkinson 1:2 divider outlines, in mm. Copper is a union of rectangles.

Input at x = 0, y = 0. The 100 ohm resistor is a JLCPCB R_0402: pads
0.56 x 0.62 mm at y = -0.5 / +0.5 (rotated 90 deg), centred on x = xr.
Every upper-arm rectangle is mirrored to the lower arm.
"""
import math

LINE = .37            # 50 ohm track of this board
PAD_X, PAD_Y = .62, .56   # R_0402 pad, rotated 90 deg
PITCH = 1.0           # R_0402 pad pitch
STUB = .30            # straight copper after the resistor pad, ends in pads 2/3


def track(points, w):
    """Axis-aligned track with square corners as rectangles."""
    out = []
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        out.append((min(x0, x1)-w/2, min(y0, y1)-w/2, max(x0, x1)+w/2, max(y0, y1)+w/2))
    return out


def length(points):
    return sum(abs(b[0]-a[0])+abs(b[1]-a[1]) for a, b in zip(points, points[1:]))


def mirror(r):
    return [(x0, -y1, x1, -y0) for x0, y0, x1, y1 in r]


def finish(name, text, arm, w, xin, xr, extra=(), extra_centre=()):
    upper = track(arm, w)
    pad = (xr-PAD_X/2, PITCH/2-PAD_Y/2, xr+PAD_X/2, PITCH/2+PAD_Y/2)
    out = (xr, PITCH/2-LINE/2, xr+PAD_X/2+STUB, PITCH/2+LINE/2)
    up = upper+[pad, out]+list(extra)
    rects = [(0., -LINE/2, xin+w/2, LINE/2)]+list(extra_centre)+up+mirror(up)
    xs = [v for r in rects for v in (r[0], r[2])]; ys = [v for r in rects for v in (r[1], r[3])]
    return dict(name=name, text=text, rects=rects, arm_width=w, arm_length=length(arm), arm=arm,
                xr=xr, xout=xr+PAD_X/2+STUB, size=(max(xs)-min(xs), max(ys)-min(ys)))


def today():
    """Wilkinson1_2.kicad_mod as it is, resistor pads added on the outputs."""
    w = .195; xin = 2.0975; top = 2.5705; right = 5.2615
    return finish('today', 'Current library ring', [(xin, 0), (xin, top), (right, top), (right, .5)], w, xin, right+.05)


def ring(top=2.95, right=2.6, w=.17, xin=.3):
    """Same ring without the 2 mm input line."""
    r = xin+right
    return finish('ring', 'Short ring', [(xin, 0), (xin, top), (r, top), (r, .5)], w, xin, r)


def folded(top=2.1, low=.35, pitch=.55, w=.15, xin=.3, legs=4):
    """Meandered arms: 'legs' vertical pieces per arm, 'pitch' apart. legs must be even."""
    x = [xin+i*pitch for i in range(int(legs))]
    arm = [(x[0], 0)]
    for i in range(int(legs)-1):
        y = top if i % 2 == 0 else low
        arm += [(x[i], y), (x[i+1], y)]
    return finish('folded', 'Folded arms', arm+[(x[-1], .5)], w, xin, x[-1])


def loaded(top=1.75, right=2.0, w=.14, xin=.3, cinx=1.1, ciny=1.1, coutx=.8, couty=.6):
    """Shorter, thinner arms. Copper patches inside the ring act as capacitors at both ends."""
    r = xin+right; y0 = .5+PAD_Y/2-.05
    patch = (r+w/2-coutx, y0, r+w/2, y0+couty)
    centre = (xin-w/2, -ciny/2, xin-w/2+cinx, ciny/2)
    return finish('loaded', 'Short arms with patches', [(xin, 0), (xin, top), (r, top), (r, .5)], w, xin, r, [patch], [centre])


FINAL = dict(gap=2.5, arm=8.2, w=.18)           # the shape in the KiCad library, no solder mask on the branches
MASK_ER = 5.08                                 # board Dk 4.5 plus solder mask, as one equivalent Dk (see coupling.py)


def hairpin(gap=2.5, arm=8.2, w=.18, xin=.3, steps=24):
    """Classic divider: each branch goes straight out, makes a round 180 degree turn and comes straight back.
    'gap' is the clear distance between the two halves of a branch, 'arm' the length of its centre line."""
    r = (gap+w)/2; xr = xin+2*r; top = (arm-math.pi*r+PITCH/2)/2; steps = int(steps)
    def side(q, y0, e):                                     # one edge of the track at radius q
        turn = [(xin+r-q*math.cos(math.pi*i/steps), top+q*math.sin(math.pi*i/steps)) for i in range(steps+1)]
        return [(xin+r-q, y0)]+turn+[(xin+r+q, PITCH/2-.1+e)]
    def polys(e=0.):
        h = w/2-e; upper = side(r+h, 0, e)+side(r-h, 0, e)[::-1]
        return [upper, [(x, -y) for x, y in upper]]
    pad = (xr-PAD_X/2, PITCH/2-PAD_Y/2, xr+PAD_X/2, PITCH/2+PAD_Y/2)
    out = (xr, PITCH/2-LINE/2, xr+PAD_X/2+STUB, PITCH/2+LINE/2)
    rects = [(0., -LINE/2, xin+w/2, LINE/2), pad, out]+mirror([pad, out])
    height = 2*(top+r+w/2)
    return dict(name='hairpin', text='Classic, round turns', rects=rects, polys=polys, arm_width=w, arm_length=arm, xr=xr, radius=r, top=top,
                xout=xr+PAD_X/2+STUB, size=(xr+PAD_X/2+STUB, height))


DESIGNS = dict(today=today, ring=ring, folded=folded, loaded=loaded, hairpin=hairpin)
