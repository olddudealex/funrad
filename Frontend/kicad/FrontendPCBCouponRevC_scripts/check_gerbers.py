"""Measure the exported copper layers and compare them with the simulated dimensions.  python check_gerbers.py <gerber folder> Couplers|Lines"""
import math
import re
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import layout as L

RES = .01                                   # mm per pixel
W, H = int(101/RES), int(101/RES)


def raster(path):
    """Dark copper of one RS-274X layer: regions, round draws, flashed circles and rectangles."""
    img = Image.new('1', (W, H)); d = ImageDraw.Draw(img)
    text = Path(path).read_text(); ap, macros, cur, pos, region, pts, unknown = {}, {}, None, (0, 0), False, [], set()
    px = lambda p: ((p[0]-L.ORIGIN[0]+.5)/RES, (-p[1]-L.ORIGIN[1]+.5)/RES)
    for m in re.finditer(r'%AM(\w+)\*(.*?)%', text, re.S):
        macros[m[1]] = m[2]
    pol = 1
    for line in text.replace('\r', '').split('\n'):
        if m := re.match(r'%ADD(\d+)(\w+),?([^*]*)\*%', line):
            ap[int(m[1])] = (m[2], [float(v) for v in m[3].split('X') if v]); continue
        if m := re.match(r'%LP([DC])\*%', line):
            pol = int(m[1] == 'D'); continue
        if line.startswith('%'):
            continue
        if line.startswith('G36'):
            region, pts = True, []; continue
        if line.startswith('G37'):
            if len(pts) > 2: d.polygon([px(p) for p in pts], fill=pol)
            region = False; continue
        if m := re.match(r'D(\d+)\*', line):
            if int(m[1]) >= 10: cur = int(m[1])
            continue
        m = re.match(r'(?:G0[123])?(?:X(-?\d+))?(?:Y(-?\d+))?(?:I-?\d+)?(?:J-?\d+)?D0([123])\*', line)
        if not m:
            continue
        new = (int(m[1])/1e6 if m[1] else pos[0], int(m[2])/1e6 if m[2] else pos[1])
        if region:
            if m[3] == '2':
                if len(pts) > 2: d.polygon([px(p) for p in pts], fill=pol)
                pts = [new]
            else: pts.append(new)
        elif m[3] in '13':
            kind, v = ap[cur]; (x0, y0), (x1, y1) = px(pos), px(new)
            if kind == 'C':
                r = v[0]/2/RES
                if m[3] == '1': d.line([x0, y0, x1, y1], fill=pol, width=max(1, round(2*r)))
                for x, y in ((x0, y0), (x1, y1)) if m[3] == '1' else ((x1, y1),): d.ellipse([x-r, y-r, x+r, y+r], fill=pol)
            elif kind == 'R':
                d.rectangle([x1-v[0]/2/RES, y1-v[1]/2/RES, x1+v[0]/2/RES, y1+v[1]/2/RES], fill=pol)
            elif kind == 'RoundRect':          # radius, then the four corner centres
                r, xs, ys = v[0], v[1:9:2], v[2:9:2]
                d.rectangle([x1+(min(xs)-r)/RES, y1-(max(ys)+r)/RES, x1+(max(xs)+r)/RES, y1-(min(ys)-r)/RES], fill=pol)
            else: unknown.add(kind)
        pos = new
    return np.array(img), unknown


def run(a, x, y, axis, value):
    """Length of the unbroken stretch of `value` through (x, y), mm."""
    i, j = round((y+.5)/RES), round((x+.5)/RES)
    line, c = (a[i], j) if axis == 'x' else (a[:, j], i)
    if line[c] != value: return 0.
    lo = hi = c
    while lo > 0 and line[lo-1] == value: lo -= 1
    while hi < len(line)-1 and line[hi+1] == value: hi += 1
    return (hi-lo+1)*RES


if __name__ == '__main__':
    L.use(sys.argv[2]); g = Path(sys.argv[1]); f = lambda s: raster(next(g.glob(s)))
    top, u1 = f('*F_Cu*'); l2, u2 = f('*In1_Cu*'); l3, u3 = f('*In2_Cu*'); bot, u4 = f('*B_Cu*'); mask, u5 = f('*F_Mask*')
    print('apertures not drawn:', u1 | u2 | u3 | u4 | u5 or 'none'); bad = n = 0
    px = lambda x, y: (round((y+.5)/RES), round((x+.5)/RES))

    def want(name, got, ref, tol=.025):
        global bad
        ok = abs(got-ref) <= tol; bad += not ok
        if not ok: print('  WRONG', name, round(float(got), 3), 'instead of', ref)
    for s in L.STRUCTURES:
        w, l = L.OPENING[s['launch']]
        for ref, x, y, side, net in s['ports']:
            at = lambda q: x+side*q
            want(ref+' pad width', run(top, at(3), y, 'y', True), 1.2)
            for q in (-1, 1): want(ref+' top gap', run(top, at(3), y+q*.85, 'y', False), .5)
            for q in (3, 5): want(ref+' L2 opening width', run(l2, at(q), y, 'y', False), w)
            end = next(q for q in np.arange(.3, 8, RES) if l2[px(at(q), y)])
            want(ref+' L2 opening end', end, L.PAD0+l)
            for name, lay in (('L3', l3), ('bottom', bot)): want(f'{ref} {name} closed', float(lay[px(at(3), y)]), 1)
            want(ref+' track width', run(top, at(6.6), y, 'y', True), L.W)
            n += 1
        for _, t in s['tracks']:                     # no solder mask anywhere on the track, L2 closed under it after the launch
            for a, b in zip(t, t[1:]):
                m = max(1, int(math.dist(a, b)/.1))
                for i in range(m+1):
                    p = (a[0]+(b[0]-a[0])*i/m, a[1]+(b[1]-a[1])*i/m)
                    r = min(abs(p[0]-q[1]) for q in s['ports'])
                    if s.get('resistor') and r > 7.2: continue
                    if not mask[px(*p)]: want(s['name']+f' track bare at {p[0]:.1f}, {p[1]:.1f}', 0, 1)
                    if r > 6.1 and not l2[px(*p)]: want(s['name']+f' L2 closed at {p[0]:.1f}, {p[1]:.1f}', 0, 1)
        if 'coupler' in s:
            _, xm, ym, _, length = s['coupler']
            want('coupler gap', run(top, xm, ym, 'y', False), .43)
            for q in (-1, 1): want('coupler width', run(top, xm, ym+q*.4, 'y', True), .37)
            want('coupler bare', float(mask[px(xm, ym)]), 1); want('coupler L2', float(l2[px(xm, ym)]), 1)
            print(f"  {s['name']}: gap {run(top, xm, ym, 'y', False):.2f} mm, coupled part {run(top, xm, ym-.57, 'x', True):.2f} mm along the outer edge")
    print(n, 'launches measured;', bad, 'values wrong')
