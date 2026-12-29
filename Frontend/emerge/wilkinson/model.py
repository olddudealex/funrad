"""Wilkinson 1:2 options in EMerge 3. Same board, rough copper, nickel and wave ports as half_wave.plain.

From Frontend/emerge:
.\\.venv-emerge3\\Scripts\\python.exe -m wilkinson.model DESIGN --name NAME [--set top=1.7] [--er 4.3] [--etch 0.0125]
P1 input, P2 and P3 outputs. The outputs fan out to 3.4 mm spacing so that the wave ports do not overlap.
The resistor is a sheet between its two pads: 100 ohm in series with an assumed 0.3 nH.
"""
import argparse, json
from pathlib import Path
import gmsh
import numpy as np
import emerge as em
from half_wave import comb_roughness as cr
from half_wave.comb_roughness import CASES, draw, prepare, solve
from .designs import DESIGNS, LINE, PITCH, PAD_Y

OUT = Path(__file__).parent/'results'
FEED, PORT_Y, PORT_W, SIDE = 2.0, 1.7, 3.0, 2.5     # mm
cr.MESHES.update(wilk_fast=dict(trace=.25, edge=.075, port=.36, substrate=.75, resolution=.18),
                 wilk=dict(trace=.18, edge=.055, port=.32, substrate=.65, resolution=.15),
                 wilk_fine=dict(trace=.14, edge=.038, port=.30, substrate=.55, resolution=.12))


def etched(rects, e):
    """Copper lost per edge. Long direction of a track is shortened by the same amount, joints still overlap."""
    return [(a if a <= 0 else a+e, b+e, c-e, d-e) for a, b, c, d in rects]


def builder(design, etch=0., resistor=100., inductance=.3e-9):
    keep = {}

    def make(p, name, return_air=True):
        em.cleanup()
        model = em.Simulation(name)
        fr4 = em.Material(er=p['er'], tand=p['tand'])
        copper = em.Material(cond=p['conductivity'], name='Copper')
        pcb = em.geo.PCBNew(p['h'], unit=1e-3, material=fr4, layers=2, trace_material=copper, thick_traces=True, trace_thickness=p['copper']*1e-3)
        xo = design['xout']; rise = PORT_Y-PITCH/2
        for x0, y0, x1, y1 in etched(design['rects'], etch):
            pcb.add_poly([x0, x1, x1, x0], [y0, y0, y1, y1], layer=1)
        for poly in design['polys'](etch) if 'polys' in design else ():
            pcb.add_poly([q[0] for q in poly], [q[1] for q in poly], layer=1)
        pcb.new(-FEED, 0, LINE, (1, 0), trace_layer=1).store('P1').straight(FEED+.1)
        for s, n in ((1, 'P2'), (-1, 'P3')):                    # out, 45 degrees apart, straight to the port
            path = pcb.new(xo-.1, s*PITCH/2, LINE, (1, 0), trace_layer=1).straight(.3)
            path.turn(-s*45, corner_type='square', dsratio=.5).straight(rise*np.sqrt(2)-.18)
            path.turn(s*45, corner_type='square', dsratio=.5)
            path.straight(xo+.2+rise+FEED-path.end.x).store(n)
        end = pcb.load('P2').x
        off = abs(pcb.load('P2').y)
        ports = [pcb.modal_port(pcb.load(n), i, height=p['port_height'], width=PORT_W, mode_type='TEM', target_neff=1.8) for i, n in enumerate(('P1', 'P2', 'P3'), 1)]
        metal = pcb.compile_paths(merge=True)
        half = max(design['size'][1]/2, off+PORT_W/2)+SIDE
        pcb.set_bounds(-FEED, -half, end, half)
        board = pcb.generate_pcb(True, merge=True)
        ground = em.geo.Box((end+FEED)*1e-3, 2*half*1e-3, p['copper']*1e-3, position=(-FEED*1e-3, -half*1e-3, (-p['h']-p['copper'])*1e-3), name='L2').set_material(copper).prio_set(pcb.conductor_priority)
        gap = PITCH/2-PAD_Y/2+etch
        keep['r'] = em.geo.Plate(np.array([design['xr']-.25, -gap, 0])*1e-3, np.array([.5, 0, 0])*1e-3, np.array([0, 2*gap, 0])*1e-3, name='R100')
        keep['gap'] = 2*gap
        air = pcb.generate_air(p['air'])
        gmsh.model.occ.synchronize()
        keep['end'] = end; keep['port_y'] = off
        return model, metal, ground, board, ports, dict(total_length=end), air
    return make, keep


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('design', choices=DESIGNS); ap.add_argument('--name'); ap.add_argument('--set', nargs='*', default=[])
    ap.add_argument('--er', type=float, default=4.5); ap.add_argument('--etch', type=float, default=0.)
    ap.add_argument('--resistor', type=float, default=100.); ap.add_argument('--inductance', type=float, default=.3)
    ap.add_argument('--mesh-level', default='wilk'); ap.add_argument('--threads', type=int, default=8)
    ap.add_argument('--frequencies', nargs='+', type=float, default=[5.3, 5.8, 6.3])
    ap.add_argument('--check', action='store_true'); ap.add_argument('--picture', action='store_true')
    a = ap.parse_args()
    kw = {k: float(v) for k, v in (s.split('=') for s in a.set)}
    design = DESIGNS[a.design](**kw); name = a.name or a.design
    copper = f'rough_er{a.er:g}'; CASES[copper] = (a.er, *CASES['rough4.5'][1:])
    make, keep = builder(design, a.etch, a.resistor)
    raw = cr.build_comb                                          # prepare() picks its builder by the word 'comb'
    real = cr.mesh

    def mesh(model, metal, sub, ports, rules):                   # add the resistor sheet after commit_geometry
        z = lambda f: a.resistor+2j*np.pi*f*a.inductance*1e-9
        model.mw.bc.LumpedElement(keep['r'], impedance_function=z, width=.5e-3, height=keep['gap']*1e-3)
        model.mesher.set_face_size(keep['r'], .1e-3)
        em.set_threads(a.threads)
        real(model, metal, sub, ports, rules)
        if a.picture:
            OUT.mkdir(exist_ok=True); picture(model, metal, keep, OUT/f'{name}.png')
    cr.mesh = mesh
    if a.check or a.picture:
        _, _, faces, end = prepare('comb', copper, a.mesh_level, builder=make)
        print('CHECK tetrahedra', sum(len(t) for t in gmsh.model.mesh.getElements(3)[1]), 'length', round(end, 3), 'port y', keep['port_y'], 'size', design['size'], 'arm', design['arm_length'], {k: len(v) for k, v in faces.items()})
        return
    OUT.mkdir(parents=True, exist_ok=True)
    solve('comb', copper, a.mesh_level, a.frequencies, name=name, out=OUT, builder=make,
          note=dict(design=a.design, set=kw, etch_per_edge_mm=a.etch, resistor=a.resistor, inductance_nH=a.inductance, size=design['size'], arm_length=design['arm_length'], xout=design['xout']))
    d = np.load(OUT/f'{name}.npz'); db = lambda v: np.round(20*np.log10(abs(v)), 2)
    for f, s in zip(d['f'], d['Smat50']):
        print(f'RESULT {name} {f/1e9:.2f} S11 {db(s[0,0])} S21 {db(s[1,0])} S31 {db(s[2,0])} S22 {db(s[1,1])} S32 {db(s[2,1])}', flush=True)


def picture(model, metal, keep, path):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    tags, xyz, _ = gmsh.model.mesh.getNodes(); xyz = np.array(xyz).reshape(-1, 3)*1e3; ix = {int(t): i for i, t in enumerate(tags)}
    fig, ax = plt.subplots(figsize=(8, 6))
    for sel, col in ((metal.face('-z'), '#c77b45'), (keep['r'], '#222')):
        for t in sel.tags:
            _, _, n = gmsh.model.mesh.getElements(2, t); tri = np.array([ix[int(i)] for i in n[0]]).reshape(-1, 3)
            ax.triplot(xyz[:, 0], xyz[:, 1], tri, color=col, lw=.5)
    ax.set_aspect('equal'); fig.savefig(path, dpi=110); plt.close(fig)


if __name__ == '__main__':
    main()
