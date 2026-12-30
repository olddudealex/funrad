"""Input and output match of the QPL9504 LNA made of one wide line piece each, in EMerge 3. Board, copper and ports as in detector_match.model.

From Frontend/emerge:
.\\.venv-emerge3\\Scripts\\python.exe -m lna_match.model NAME --side out [--w 1.5] [--l 5.0] [--neck .5] [--er 4.3] [--etch 0.0125] [--check]
P1 LNA side, P2 50 ohm side. The centre of the LNA pad (pin 2 or 7) is at x = FEED, the end of a FEED mm track from P1 (x = 0).
From there: 'neck' mm of narrow track, the wide piece w x l, 50 ohm track, 0402 capacitor (DC block, sheet with 3.3 pF, 0.25 nH, 0.3 ohm).
side 'out' has the pad of the 5 V choke on the 50 ohm track; the choke (12 nH, own resonance 5.5 GHz, Q 30) is a sheet from this pad to the ground layer.
"""
import argparse
from pathlib import Path
import gmsh
import numpy as np
import emerge as em
from half_wave import comb_roughness as cr
from half_wave.comb_roughness import CASES, prepare, solve

OUT = Path(__file__).parent/'results'
W, NECK_W, FEED, PORT_W, SIDE = .37, .25, 2.0, 3.0, 2.0         # mm: 50 ohm track, neck (= LNA pad width), track to each port, port width, board beyond the copper
PAD_L, PAD_W, PITCH = .56, .62, 1.0                             # mm: JLCPCB 0402 pads
GAP = dict(out=1.12, **{'in': .30})                             # mm: 50 ohm track from the wide piece to the capacitor pad
CHOKE_X = .61                                                   # mm: from the wide piece to the centre of the choke pad
cr.MESHES.update(lna_fast=dict(trace=.28, edge=.08, port=.36, substrate=.75, resolution=.18),
                 lna=dict(trace=.20, edge=.055, port=.32, substrate=.65, resolution=.15),
                 lna_fine=dict(trace=.15, edge=.038, port=.30, substrate=.55, resolution=.12))


def choke(f, l=12e-9, srf=5.5e9, q=30.):
    w = 2*np.pi*f; z = 1j*w*l+w*l/q
    return 1/(1/z+1j*w/((2*np.pi*srf)**2*l))


def copper(side, w, l, neck, e=0.):
    """Rectangles x0, y0, x1, y1 in mm, x from the centre of the LNA pad; e = copper lost per edge. Also centre of capacitor and choke pad."""
    h = W/2-e; end = neck+l; xc = end+GAP[side]+PAD_L/2+PITCH/2; ch = None
    r = [(-.1, -h, 0, h), (-.05, -NECK_W/2+e, neck+e, NECK_W/2-e), (neck+e, -w/2+e, end-e, w/2-e), (end-e-.01, -h, xc-PITCH/2, h), (xc+PITCH/2, -h, xc+PITCH/2+PAD_L/2+.1, h)]
    r += [(xc+s*PITCH/2-PAD_L/2+e, -PAD_W/2+e, xc+s*PITCH/2+PAD_L/2-e, PAD_W/2-e) for s in (-1, 1)]
    if side == 'out':
        ch = (end+CHOKE_X, -W/2-PAD_L/2); r.append((ch[0]-PAD_W/2+e, ch[1]-PAD_L/2+e, ch[0]+PAD_W/2-e, -h+.05))
    return r, xc, ch


def builder(side, w, l, neck, etch):
    keep = {}
    def make(p, name, return_air=True):
        em.cleanup(); model = em.Simulation(name)
        fr4 = em.Material(er=p['er'], tand=p['tand']); cu = em.Material(cond=p['conductivity'], name='Copper')
        pcb = em.geo.PCBNew(p['h'], unit=1e-3, material=fr4, layers=2, trace_material=cu, thick_traces=True, trace_thickness=p['copper']*1e-3)
        rects, xc, ch = copper(side, w, l, neck, etch)
        for x0, y0, x1, y1 in rects: pcb.add_poly([FEED+x0, FEED+x1, FEED+x1, FEED+x0], [y0, y0, y1, y1], layer=1)
        xo = xc+PITCH/2+PAD_L/2; t = W-2*etch
        pcb.new(0, 0, t, (1, 0), trace_layer=1).store('P1').straight(FEED)
        pcb.new(FEED+xo, 0, t, (1, 0), trace_layer=1).straight(FEED).store('P2')
        end = pcb.load('P2').x
        ports = [pcb.modal_port(pcb.load(n), i, height=p['port_height'], width=PORT_W, mode_type='TEM', target_neff=1.8) for i, n in enumerate(('P1', 'P2'), 1)]
        metal = pcb.compile_paths(merge=True); half = max(w/2, PORT_W/2)+SIDE
        pcb.set_bounds(0, -half, end, half); board = pcb.generate_pcb(True, merge=True)
        ground = em.geo.Box(end*1e-3, 2*half*1e-3, p['copper']*1e-3, position=(0, -half*1e-3, (-p['h']-p['copper'])*1e-3), name='L2').set_material(cu).prio_set(pcb.conductor_priority)
        gap = PITCH-PAD_L+2*etch
        keep.update(gap=gap, end=end, xc=xc, half=half, h=p['h'], cap=em.geo.Plate(np.array([FEED+xc-gap/2, -.25, 0])*1e-3, np.array([gap, 0, 0])*1e-3, np.array([0, .5, 0])*1e-3, name='C0402'))
        if ch: keep['choke'] = em.geo.Plate(np.array([FEED+ch[0]-.2, ch[1], -p['h']])*1e-3, np.array([.4, 0, 0])*1e-3, np.array([0, 0, p['h']])*1e-3, name='L0402')
        air = pcb.generate_air(p['air']); gmsh.model.occ.synchronize()
        return model, metal, ground, board, ports, dict(total_length=end), air
    return make, keep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('name'); ap.add_argument('--side', choices=('in', 'out'), required=True)
    ap.add_argument('--w', type=float); ap.add_argument('--l', type=float); ap.add_argument('--neck', type=float, default=.5)
    ap.add_argument('--er', type=float, default=4.5); ap.add_argument('--etch', type=float, default=0.)
    ap.add_argument('--cap', type=float, default=3.3); ap.add_argument('--esl', type=float, default=.25); ap.add_argument('--srf', type=float, default=5.5)
    ap.add_argument('--mesh-level', default='lna'); ap.add_argument('--threads', type=int, default=8)
    ap.add_argument('--frequencies', nargs='+', type=float, default=[5.7, 5.8, 5.9])
    ap.add_argument('--check', action='store_true'); ap.add_argument('--view3d', action='store_true')
    a = ap.parse_args(); a.w = a.w or dict(out=1.5).get(a.side, 1.6); a.l = a.l or dict(out=5.0).get(a.side, 1.2)
    case = f'rough_er{a.er:g}'; CASES[case] = (a.er, *CASES['rough4.5'][1:])
    make, keep = builder(a.side, a.w, a.l, a.neck, a.etch); real = cr.mesh
    def mesh(model, metal, sub, ports, rules):
        z = lambda f: .3+2j*np.pi*f*a.esl*1e-9+1/(2j*np.pi*f*a.cap*1e-12)
        model.mw.bc.LumpedElement(keep['cap'], impedance_function=z, width=.5e-3, height=keep['gap']*1e-3); model.mesher.set_face_size(keep['cap'], .1e-3)
        if 'choke' in keep:
            model.mw.bc.LumpedElement(keep['choke'], impedance_function=lambda f: choke(f, srf=a.srf*1e9), width=.4e-3, height=keep['h']*1e-3); model.mesher.set_face_size(keep['choke'], .1e-3)
        em.set_threads(a.threads); real(model, metal, sub, ports, rules)
    cr.mesh = mesh; OUT.mkdir(parents=True, exist_ok=True)
    if a.check or a.view3d:
        model, parts, faces, end = prepare('comb', case, a.mesh_level, builder=make)
        print('CHECK tetrahedra', sum(len(t) for t in gmsh.model.mesh.getElements(3)[1]), 'length', round(end, 3), {k: len(v) for k, v in faces.items()}, 'cap', keep['cap'].tags, 'choke', keep['choke'].tags if 'choke' in keep else None)
        return (model, parts, faces, keep) if a.view3d else None
    solve('comb', case, a.mesh_level, a.frequencies, name=a.name, out=OUT, builder=make,
          note=dict(side=a.side, w=a.w, l=a.l, neck=a.neck, etch_per_edge_mm=a.etch, cap_pF=a.cap, esl_nH=a.esl, choke_srf_GHz=a.srf if a.side == 'out' else None, feed=FEED))


if __name__ == '__main__': main()
