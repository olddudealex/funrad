"""1:4 divider: three copies of the 1:2 divider 'hairpin' (library part Wilkinson_1to2_5GHz8) joined by two 50 ohm tracks.

From Frontend/emerge:
.\\.venv-emerge3\\Scripts\\python.exe -m wilkinson.four_way --name w4 [--check] [--mesh-level wilk_fast] [--set y2=4.3]
P1 input; P2, P3 outputs of the upper divider, P4, P5 of the lower one (from top to bottom).
"""
import argparse, math
import gmsh
import numpy as np
import emerge as em
from half_wave import comb_roughness as cr
from half_wave.comb_roughness import CASES, prepare, solve
from .designs import LINE, PITCH, PAD_Y, hairpin
from .model import FEED, OUT, PORT_W, PORT_Y, SIDE

cr.MESHES.update(four_a=dict(trace=.30, edge=.09, port=.45, substrate=1.0, resolution=.22),
                 four_b=dict(trace=.40, edge=.11, port=.50, substrate=1.4, resolution=.25))      # lighter meshes: the whole 1:4 needs much memory
LINK = dict(y2=4.3, radius=.8, lead=.1)      # y of the second dividers, bend radius of the two tracks, straight piece before the bend


def link(xout, y2, radius, lead, steps=16, over=.05):
    """Outline of the upper track from output +PITCH/2 of the first divider to the input of the second. Returns it and the length."""
    y0 = PITCH/2; xv = xout+lead+radius; arc = [math.pi/2*i/steps for i in range(steps+1)]; h = LINE/2
    c1 = (xout+lead, y0+radius); c2 = (xv+radius, y2-radius)
    def side(e):                                       # e > 0: left side in the running direction
        a = [(c1[0]+(radius-e)*math.sin(t), c1[1]-(radius-e)*math.cos(t)) for t in arc]
        b = [(c2[0]-(radius+e)*math.cos(t), c2[1]+(radius+e)*math.sin(t)) for t in arc]
        return [(xout-over, y0+e)]+a+b+[(c2[0]+over, y2+e)]
    return side(h)+side(-h)[::-1], lead+math.pi*radius+(y2-y0-2*radius)


def design(etch=0., **kw):
    g = {**LINK, **kw}; d = hairpin(); xd = d['xout']+g['lead']+2*g['radius']
    poly, n = link(d['xout'], **g); polys = [poly, [(x, -y) for x, y in poly]]
    rects = []
    for x, y in ((0, 0), (xd, g['y2']), (xd, -g['y2'])):
        rects += [(a+x, b+y, c+x, e+y) for a, b, c, e in d['rects']]
        polys += [[(u+x, v+y) for u, v in q] for q in d['polys'](etch)]
    return dict(rects=rects, polys=polys, resistors=[(d['xr'], 0), (xd+d['xr'], g['y2']), (xd+d['xr'], -g['y2'])], xout=xd+d['xout'], y2=g['y2'],
                size=(xd+d['xout'], 2*g['y2']+d['size'][1]), link=n, set=g)


def builder(g, height=2.5):
    keep = dict(r=[])

    def make(p, name, return_air=True):
        em.cleanup()
        model = em.Simulation(name)
        fr4 = em.Material(er=p['er'], tand=p['tand']); copper = em.Material(cond=p['conductivity'], name='Copper')
        pcb = em.geo.PCBNew(p['h'], unit=1e-3, material=fr4, layers=2, trace_material=copper, thick_traces=True, trace_thickness=p['copper']*1e-3)
        for x0, y0, x1, y1 in g['rects']: pcb.add_poly([x0, x1, x1, x0], [y0, y0, y1, y1], layer=1)
        for q in g['polys']: pcb.add_poly([u for u, _ in q], [v for _, v in q], layer=1)
        pcb.new(-FEED, 0, LINE, (1, 0), trace_layer=1).store('P1').straight(FEED+.1)
        xo = g['xout']; rise = PORT_Y-PITCH/2
        for n, y, s in (('P2', g['y2'], 1), ('P3', g['y2'], -1), ('P4', -g['y2'], 1), ('P5', -g['y2'], -1)):
            path = pcb.new(xo-.1, y+s*PITCH/2, LINE, (1, 0), trace_layer=1).straight(.3)
            path.turn(-s*45, corner_type='square', dsratio=.5).straight(rise*np.sqrt(2)-.18)
            path.turn(s*45, corner_type='square', dsratio=.5)
            path.straight(xo+.2+rise+FEED-path.end.x).store(n)
        end = pcb.load('P2').x
        ports = [pcb.modal_port(pcb.load(f'P{i}'), i, height=p['port_height'], width=PORT_W, mode_type='TEM', target_neff=1.8) for i in range(1, 6)]
        metal = pcb.compile_paths(merge=True)
        half = max(g['size'][1]/2, g['y2']+PORT_Y+PORT_W/2)+SIDE
        pcb.set_bounds(-FEED, -half, end, half)
        board = pcb.generate_pcb(True, merge=True)
        ground = em.geo.Box((end+FEED)*1e-3, 2*half*1e-3, p['copper']*1e-3, position=(-FEED*1e-3, -half*1e-3, (-p['h']-p['copper'])*1e-3), name='L2').set_material(copper).prio_set(pcb.conductor_priority)
        gap = PITCH/2-PAD_Y/2; keep['gap'] = 2*gap
        keep['r'] = [em.geo.Plate(np.array([x-.25, y-gap, 0])*1e-3, np.array([.5, 0, 0])*1e-3, np.array([0, 2*gap, 0])*1e-3, name=f'R{i}') for i, (x, y) in enumerate(g['resistors'], 1)]
        air = pcb.generate_air(p['air'])
        gmsh.model.occ.synchronize()
        return model, metal, ground, board, ports, dict(total_length=end), air
    return make, keep


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--name', default='w4'); ap.add_argument('--set', nargs='*', default=[]); ap.add_argument('--er', type=float, default=4.5)
    ap.add_argument('--resistor', type=float, default=100.); ap.add_argument('--inductance', type=float, default=.3)
    ap.add_argument('--mesh-level', default='wilk_fast'); ap.add_argument('--threads', type=int, default=16)
    ap.add_argument('--frequencies', nargs='+', type=float, default=[5.3, 5.8, 6.3]); ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    g = design(**{k: float(v) for k, v in (s.split('=') for s in a.set)})
    copper = f'rough_er{a.er:g}'; CASES[copper] = (a.er, *CASES['rough4.5'][1:])
    make, keep = builder(g); real = cr.mesh

    def mesh(model, metal, sub, ports, rules):                   # add the resistor sheets after commit_geometry
        z = lambda f: a.resistor+2j*np.pi*f*a.inductance*1e-9
        for r in keep['r']:
            model.mw.bc.LumpedElement(r, impedance_function=z, width=.5e-3, height=keep['gap']*1e-3)
            model.mesher.set_face_size(r, .1e-3)
        em.set_threads(a.threads)
        real(model, metal, sub, ports, rules)
    cr.mesh = mesh
    if a.check:
        _, _, faces, end = prepare('comb', copper, a.mesh_level, builder=make)
        print('CHECK tetrahedra', sum(len(t) for t in gmsh.model.mesh.getElements(3)[1]), 'length', round(end, 3), 'size', g['size'], 'link', g['link'], {k: len(v) for k, v in faces.items()}); return
    solve('comb', copper, a.mesh_level, a.frequencies, name=a.name, out=OUT, builder=make,
          note=dict(design='four_way', set=g['set'], resistor=a.resistor, inductance_nH=a.inductance, size=g['size'], link_length=g['link'], xout=g['xout']))
    d = np.load(OUT/f'{a.name}.npz'); db = lambda v: np.round(20*np.log10(abs(v)), 2)
    for f, s in zip(d['f'], d['Smat50']):
        print(f'RESULT {a.name} {f/1e9:.2f} S11 {db(s[0,0])} Sn1 {db(s[1:,0])} Snn {db(np.diag(s)[1:])} S32 {db(s[2,1])} S42 {db(s[3,1])} S43 {db(s[3,2])} S52 {db(s[4,1])}', flush=True)


if __name__ == '__main__':
    main()
