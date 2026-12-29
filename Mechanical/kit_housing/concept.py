"""Housing concept. One aluminium RF box (flat base plate, frame with the TX/RX wall, flat lid), used in two versions:
   kit    on a printed box with the BoraXEVB kit and a small link board
   radar  on an aluminium lower box with a custom Zynq board
Run with FreeCAD's python:
   "C:/Program Files/FreeCAD 1.0/bin/python.exe" concept.py <frontend.step> <folder for the STL files>
z = 0 is the bottom face of the kit PCB. x, y as in the maker's STEP model. All in mm."""
import sys, os
sys.path += [r'C:\Program Files\FreeCAD 1.0\bin', r'C:\Program Files\FreeCAD 1.0\lib']
import FreeCAD as App, Part, MeshPart
V = App.Vector
HERE = os.path.dirname(os.path.abspath(__file__))
FE, OUT = sys.argv[1], sys.argv[2]
KIT = os.path.join(HERE, '../../Bora/boraxevb_3D_step_cs143714/boraxevb_3D_step_cs143714.stp')
box = lambda x0, x1, y0, y1, z0, z1: Part.makeBox(x1-x0, y1-y0, z1-z0, V(x0, y0, z0))
cyl = lambda x, y, r, z0, z1: Part.makeCylinder(r, z1-z0, V(x, y, z0))
def rbox(x0, x1, y0, y1, z0, z1, r):                 # box with rounded vertical corners, as a milling cutter leaves them
    b = box(x0, x1, y0, y1, z0, z1); return b.makeFillet(r, [e for e in b.Edges if e.BoundBox.ZLength > z1-z0-1e-6])
def cut(a, *b): return a.cut(Part.makeCompound(list(b)))
def fuse(a, *b): return a.multiFuse(list(b)).removeSplitter()

# ================= frozen interface between the RF box and whatever is below it =================
J = (59.99, 108.9)                                   # centre of the ERM8 connector (= FMC centre on the kit)
ERX = 16.                                            # ERM8-09.0 with ERF8-07.0, board to board
FL = [(15.5, 5), (15.5, 113), (122.5, 5), (122.5, 113)]   # M3 flange screws
WIN = (47.5, 7.1)                                    # floor window, 0.75 mm around the connector body
OX = (10.5, 127.5)                                   # flange width

# ---- heights
KT = 1.75; FMC = 10.; PCB = 1.6
ad0 = KT+FMC; ad1 = ad0+1.6; fe0 = ad1+ERX; fe1 = fe0+PCB
GAP, FLOOR, LID, W = 3., 2., 3., 4.
af1 = fe0-GAP; af0 = af1-FLOOR; pl1 = af0; pl0 = pl1-LID
WT = fe1+6.5; TOP = WT+2.                            # room for the 5.08 mm shield cans; 1.8 mm of frame stays above the SMA slots
fx = lambda X, Y: (J[0]+120-Y, J[1]+74-X)            # frontend board coordinates -> kit coordinates

# ================= real models =================
kit = Part.Shape(); kit.read(KIT)
fe = Part.Shape(); fe.read(FE)
zb0 = max(fe.Solids, key=lambda s: s.BoundBox.XLength*s.BoundBox.YLength).BoundBox.ZMin
fe.rotate(V(0, 0, 0), V(0, 0, 1), -90); fe.translate(V(J[0]+120, J[1]+74, fe0-zb0))

# ================= RF box (the same three parts in both versions) =================
x0, x1 = fx(0, 156)[0]-1, fx(0, 66)[0]+1; y0, y1 = fx(190, 0)[1]-.3, fx(64.5, 0)[1]+1
OY = (y0-W, y1+W)
mix = [fx(156, Y) for Y in (105, 116, 127, 139)]                     # the four mixers
sma = sorted(fx(190, Y)[0] for Y in (76, 98, 114, 130, 146))
yy = [OY[0]+W/2+k*(OY[1]-OY[0]-W)/5 for k in range(6)]
LS = [(x, y) for x in (x0-W/2, x1+W/2) for y in yy] + [(x, y1+W/2) for x in (x0+22, x0+46, x0+70)] \
   + [((a+b)/2, y0-W/2) for a, b in zip(sma, sma[1:])]                # M2 screws: lid from the top, base plate from below
FH = [(X, Y) for X in (68.5, 127, 180) for Y in (70, 152)]            # proposed frontend holes, M2.5, frontend coordinates
WH = [(X, 95.5) for X in (86, 122, 160)]                              # proposed M2 holes under the wall
def fbox(X0, X1, Y0, Y1, z0, z1): (ax, ay), (bx, by) = fx(X0, Y0), fx(X1, Y1); return box(min(ax, bx), max(ax, bx), min(ay, by), max(ay, by), z0, z1)
# base plate: flat, only holes
plate = cut(box(*OX, *OY, af0, af1), rbox(J[0]-WIN[0]/2, J[0]+WIN[0]/2, J[1]-WIN[1]/2, J[1]+WIN[1]/2, af0-1, af1+1, 1.),
            *[cyl(x, y, 1.7, af0-1, af1+1) for x, y in FL], *[cyl(x, y, 1.1, af0-1, af1+1) for x, y in LS], *[Part.makeCone(2.1, 1.1, 1.0, V(x, y, af0)) for x, y in LS])
# frame: four walls, lugs for the PCB, and the wall between TX and RX (steps aside between the TX and the first RX connector)
lugs = [fbox(X-3, X+3, *((Y-3.5, 65) if Y < 100 else (157, Y+3.5)), fe1, fe1+4) for X, Y in FH]
wall = [fbox(63.5, 181, 94, 97, fe1, WT), fbox(178, 181, 85.5, 97, fe1, WT), fbox(178, 190.3, 85.5, 88.5, fe1, WT)]
frame = fuse(cut(box(x0-W, x1+W, *OY, af1, WT), rbox(x0, x1, y0, y1, af1-1, WT+1, 2.)), *lugs, *wall)
frame = cut(frame, *[box(x-5.2, x+5.2, y0-W-1, y0+.1, af1-1, fe0+5.94+.3) for x in sma], fbox(111, 115, 93, 98, fe1-.1, fe1+2),
            *[cyl(x, y, .8, WT-5, WT+1) for x, y in LS], *[cyl(x, y, .8, af1-1, af1+5) for x, y in LS],
            *[cyl(*fx(*p), 1.05, fe1-1, fe1+3.5) for p in FH], *[cyl(*fx(*p), .8, fe1-1, fe1+5) for p in WH])
lid = cut(box(x0-W, x1+W, *OY, WT, TOP), *[cyl(x, y, 1.1, WT-1, TOP+1) for x, y in LS])
pad = box(min(p[0] for p in mix)-4, max(p[0] for p in mix)+4, mix[0][1]-4, mix[0][1]+4, af1, fe0)   # soft thermal pad under the mixers

# ================= version 1: kit =================
HM = [(28.5, 110.9), (91.49, 110.9)]
link = cut(box(24.5, 95.5, 99, 119, ad0, ad1), *[cyl(x, y, 1.35, ad0-1, ad1+1) for x, y in HM])
fmc = box(J[0]-27.9, J[0]+27.9, 100.34, 117.46, KT, ad0)
erf = box(J[0]-23, J[0]+23, J[1]-3, J[1]+3, ad1, ad1+7)
spacers = Part.makeCompound([cut(cyl(x, y, 2., a, c), cyl(x, y, 1.3, a, c)) for x, y in HM for a, c in ((KT, ad0), (ad1, af0))])
som = box(16, 99.2, 34.8, 93.1, 6.75, 17.)           # Bora Lite on its adapter, height is an ESTIMATE
KH = [(5, 5), (5, 104.62), (156.74, 5), (156.74, 104.62)]
P = 3.; cx0, cx1, cy0, cy1 = -1.5, 162.74, -1.5, 121.12; zb = -5.
def port(q, c=1.): return box(q[0]-c, q[1]+c, q[2]-c, q[3]+c, KT-.5, q[4]+c)
ports = [port(q) for q in ((160, 172, 31.83, 48.18, 17.54), (160, 172, 11.19, 27.54, 17.54), (160, 172, 65.58, 96.98, 14.24),
         (144.09, 153.09, 119, 126, 12.74), (128.52, 140.72, 119, 126, 10.35), (-6, 1, 11.39, 19.09, 5.73),
         (-6, 1, 21.98, 37.72, 6.83), (12.45, 28.19, -6, 1, 6.83), (115.94, 127.27, -6, 1, 4.74))]
vents = [box(x, x+2.5, a, b, 9, 18) for a, b in ((-6, 0), (120, 126)) for x in range(34, 112, 6)] + [box(-6, 0, y, y+2.5, 12.5, 19) for y in range(45, 96, 6)]
base = fuse(cut(box(cx0-P, cx1+P, cy0-P, cy1+P, zb-3, pl0), box(cx0, cx1, cy0, cy1, zb, pl0+1)), *[cyl(x, y, 3.5, zb, 0) for x, y in KH])
base = cut(base, *[cyl(x, y, 1.7, zb-4, 1) for x, y in KH], *ports, *vents)
plid = fuse(box(cx0-P, cx1+P, cy0-P, cy1+P, pl0, pl1), *[cyl(x, y, 3.4, KT, pl0) for x, y in KH], *[cyl(x, y, 4, pl0-4, pl0) for x, y in FL])
plid = cut(plid, box(22.5, 97.5, 97.5, 120.6, pl0-1, pl1+1), *[cyl(x, y, 2, KT-1, KT+8) for x, y in KH], *[cyl(x, y, 2, pl0-5, pl1+1) for x, y in FL],
           *[box(133, 160, y, y+2.5, pl0-1, pl1+1) for y in range(20, 98, 6)])

# ================= version 2: full radar =================
UNDER, LW, LF = 8., 3., 2.                           # height below the Zynq board, wall and floor thickness
lz1 = ad0-UNDER; lz0 = lz1-LF
bx0, bx1, by0, by1 = OX[0]+LW+1, OX[1]-LW-1, OY[0]+LW+1, OY[1]-LW-1
ZH = [(x, y) for x in (bx0+4, bx1-4) for y in (by0+4, 60., by1-4)]
notch = [box(x-6, x+6, y-4.4, y+4.4, 0, 30) for x, y in FL]
zynq_pcb = cut(box(bx0, bx1, by0, by1, ad0, ad1), *notch, *[cyl(x, y, 1.35, ad0-1, ad1+1) for x, y in ZH])
Z = (69., 40.); chip = box(Z[0]-8.5, Z[0]+8.5, Z[1]-8.5, Z[1]+8.5, ad0-1.6, ad0)
eth = box(92, 108, by1-20, OY[1]+.5, ad0-6.5, ad1+5.5); pwr = box(22, 31, by1-13, OY[1]+.5, ad1, ad1+10)   # placeholders
zynq_pcb = fuse(cut(zynq_pcb, box(91.7, 108.3, by1-20.3, by1+1, ad0-1, ad1+1)), chip)
low = cut(box(*OX, *OY, lz0, af0), rbox(OX[0]+LW, OX[1]-LW, OY[0]+LW, OY[1]-LW, lz1, af0+1, 3.))
low = fuse(low, *[box(*((OX[0], x+3.5) if x < 60 else (x-3.5, OX[1])), y-3.5, y+3.5, lz1, af0) for x, y in FL], *[cyl(x, y, 3, lz1, ad0) for x, y in ZH],
           box(Z[0]-9, Z[0]+9, Z[1]-9, Z[1]+9, lz1, ad0-1.6-.5))
low = cut(low, *[cyl(x, y, 1.25, af0-10, af0+1) for x, y in FL], *[cyl(x, y, 1.05, ad0-6, ad0+1) for x, y in ZH],
          box(91.7, 108.3, OY[1]-LW-1, OY[1]+1, ad0-6.8, ad1+5.8), box(21.7, 31.3, OY[1]-LW-1, OY[1]+1, ad1-.3, ad1+10.3))

common = dict(rf_plate=plate, rf_frame=frame, rf_lid=lid, pad=pad, frontend=fe, erf=erf)
v1 = dict(common, kit=kit, som=som, fmc=fmc, link=link, spacers=spacers, kit_base=base, kit_lid=plid)
v2 = dict(common, zynq_board=zynq_pcb, ethernet=eth, power=pwr, lower_box=low)

# ================= checks =================
def tight(s):                                        # the CAD bounding boxes are too large for curved parts
    b = App.BoundBox(); [b.add(p) for p in s.tessellate(.1)[0]]; b.enlarge(.02); return b
SOL = {}
def solids(s):
    if id(s) not in SOL: SOL[id(s)] = (s, [(t, tight(t)) for t in s.Solids])
    return SOL[id(s)][1]
def clash(a, b):
    v = 0
    for s, p in solids(a):
        for t, q in solids(b):
            if p.intersect(q): v += abs(s.common(t).Volume)
    return round(v, 2)
print('control, must be > 0: ERM8 inside ERF8 =', clash(erf, fe))
MAY = [{'erf', 'frontend'}, {'kit', 'fmc'}, {'kit', 'som'}]          # plugged together, or a simplified block
for nm, v in (('kit', v1), ('radar', v2)):
    n = list(v); bad = 0
    for i, a in enumerate(n):
        for b in n[i+1:]:
            if {a, b} in MAY: continue
            c = clash(v[a], v[b])
            if c > .01: bad += 1; print('  ', nm, a, '/', b, c, 'mm3', flush=True)
    print(nm, 'version: pairs that collide:', bad)
for n in ('rf_plate', 'rf_frame', 'rf_lid', 'kit_base', 'kit_lid', 'lower_box', 'zynq_board'):
    s = dict(v1, **v2)[n]; q = s.BoundBox; print('%-10s solids %d valid %s  %.1f x %.1f x %.1f mm' % (n, len(s.Solids), s.isValid(), q.XLength, q.YLength, q.ZLength))
print('frontend parts to lid', round(WT-max(q.ZMax for t, q in solids(fe)), 2), '| screws per plate', len(LS), '| lowest frontend part above the plate', round(min(q.ZMin for t, q in solids(fe) if q.ZMin > af1)-af1, 2))
def size(v, n): b = Part.makeCompound([v[k] for k in n]).BoundBox; return '%.1f x %.1f x %.1f' % (b.XLength, b.YLength, b.ZLength)
print('kit version', size(v1, ('rf_plate', 'rf_lid', 'kit_base', 'kit_lid')), '| radar version', size(v2, ('rf_plate', 'rf_lid', 'lower_box')))
print('free height over the Zynq board', af0-ad1, 'under', UNDER, '| board %.1f x %.1f' % (bx1-bx0, by1-by0))

# ================= files =================
os.makedirs(OUT, exist_ok=True)
for n, s in dict(v1, **v2).items(): MeshPart.meshFromShape(Shape=s, LinearDeflection=.1, AngularDeflection=.4).write(os.path.join(OUT, n+'.stl'))
for fn, v in (('kit_version.step', v1), ('radar_version.step', v2)):
    doc = App.newDocument(fn[:3]); o = []
    for n, s in v.items():
        if n not in ('kit', 'frontend'): q = doc.addObject('Part::Feature', n); q.Shape = s; q.Label = n; o.append(q)
    Part.export(o, os.path.join(HERE, fn))
