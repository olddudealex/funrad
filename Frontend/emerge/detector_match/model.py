"""Input match of the AD8318 detectors made of lines only, in EMerge 3. Board, copper and ports as in wilkinson.model.

From Frontend/emerge:
.\\.venv-emerge3\\Scripts\\python.exe -m detector_match.model NAME [--line 4.15] [--stub 2.05] [--er 4.3] [--etch 0.0125] [--check] [--view3d]
P1 chip side, P2 attenuator side. The AD8318 pin 14 pad has its centre at x = FEED, the end of a FEED mm track from P1 (x = 0).
'line' runs from there to the middle of the stubs, 'stub' from the middle of the line to each open end.
The 0402 capacitor (DC block) sits on its two pads as a sheet with 3.3 pF, 0.25 nH and 0.3 ohm.
"""
import argparse, json
from pathlib import Path
import gmsh
import numpy as np
import emerge as em
from half_wave import comb_roughness as cr
from half_wave.comb_roughness import CASES, draw, prepare, solve

OUT = Path(__file__).parent/'results'
W, FEED, PORT_W, SIDE = .37, 2.0, 3.0, 2.5          # mm: 50 ohm track, track to each port, port width, board beyond the copper
PAD_L, PAD_W, PITCH, GAP = .56, .62, 1.0, .30       # mm: JLCPCB C_0402 pads; free track between stub and first pad
cr.MESHES.update(match_fast=dict(trace=.25, edge=.075, port=.36, substrate=.75, resolution=.18),
                 match=dict(trace=.18, edge=.055, port=.32, substrate=.65, resolution=.15),
                 match_fine=dict(trace=.14, edge=.038, port=.30, substrate=.55, resolution=.12))


def copper(line, stub, e=0.):
    """Rectangles x0, y0, x1, y1 in mm; e = copper lost per edge. Also the centre of the capacitor."""
    h = W/2-e; xc = line+W/2+GAP+PAD_L/2+PITCH/2
    r = [(-.1, -h, xc-PITCH/2, h), (xc+PITCH/2, -h, xc+PITCH/2+PAD_L/2+.1, h)]
    if stub: r.append((line-h, -stub+e, line+h, stub-e))
    return r+[(xc+s*PITCH/2-PAD_L/2+e, -PAD_W/2+e, xc+s*PITCH/2+PAD_L/2-e, PAD_W/2-e) for s in (-1, 1)], xc


def builder(line, stub, etch):
    keep = {}
    def make(p, name, return_air=True):
        em.cleanup(); model = em.Simulation(name)
        fr4 = em.Material(er=p['er'], tand=p['tand']); cu = em.Material(cond=p['conductivity'], name='Copper')
        pcb = em.geo.PCBNew(p['h'], unit=1e-3, material=fr4, layers=2, trace_material=cu, thick_traces=True, trace_thickness=p['copper']*1e-3)
        rects, xc = copper(line, stub, etch)
        for x0, y0, x1, y1 in rects: pcb.add_poly([FEED+x0, FEED+x1, FEED+x1, FEED+x0], [y0, y0, y1, y1], layer=1)
        xo = xc+PITCH/2+PAD_L/2; w = W-2*etch
        pcb.new(0, 0, w, (1, 0), trace_layer=1).store('P1').straight(FEED)
        pcb.new(FEED+xo, 0, w, (1, 0), trace_layer=1).straight(FEED).store('P2')
        end = pcb.load('P2').x
        ports = [pcb.modal_port(pcb.load(n), i, height=p['port_height'], width=PORT_W, mode_type='TEM', target_neff=1.8) for i, n in enumerate(('P1', 'P2'), 1)]
        metal = pcb.compile_paths(merge=True); half = max(stub, PORT_W/2)+SIDE
        pcb.set_bounds(0, -half, end, half); board = pcb.generate_pcb(True, merge=True)
        ground = em.geo.Box(end*1e-3, 2*half*1e-3, p['copper']*1e-3, position=(0, -half*1e-3, (-p['h']-p['copper'])*1e-3), name='L2').set_material(cu).prio_set(pcb.conductor_priority)
        gap = PITCH-PAD_L+2*etch
        keep.update(gap=gap, end=end, xc=xc, cap=em.geo.Plate(np.array([FEED+xc-gap/2, -.25, 0])*1e-3, np.array([gap, 0, 0])*1e-3, np.array([0, .5, 0])*1e-3, name='C0402'))
        air = pcb.generate_air(p['air']); gmsh.model.occ.synchronize()
        return model, metal, ground, board, ports, dict(total_length=end), air
    return make, keep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('name'); ap.add_argument('--line', type=float, default=4.15); ap.add_argument('--stub', type=float, default=2.05)
    ap.add_argument('--er', type=float, default=4.5); ap.add_argument('--etch', type=float, default=0.); ap.add_argument('--cap', type=float, default=3.3); ap.add_argument('--esl', type=float, default=.25)
    ap.add_argument('--mesh-level', default='match'); ap.add_argument('--threads', type=int, default=8)
    ap.add_argument('--frequencies', nargs='+', type=float, default=[5.6, 5.8, 6.0])
    ap.add_argument('--check', action='store_true'); ap.add_argument('--view3d', action='store_true')
    a = ap.parse_args(); case = f'rough_er{a.er:g}'; CASES[case] = (a.er, *CASES['rough4.5'][1:])
    make, keep = builder(a.line, a.stub, a.etch); real = cr.mesh
    def mesh(model, metal, sub, ports, rules):
        z = lambda f: .3+2j*np.pi*f*a.esl*1e-9+1/(2j*np.pi*f*a.cap*1e-12)
        model.mw.bc.LumpedElement(keep['cap'], impedance_function=z, width=.5e-3, height=keep['gap']*1e-3)      # current flows along x
        model.mesher.set_face_size(keep['cap'], .1e-3); em.set_threads(a.threads); real(model, metal, sub, ports, rules)
    cr.mesh = mesh; OUT.mkdir(parents=True, exist_ok=True)
    if a.check or a.view3d:
        model, parts, faces, end = prepare('comb', case, a.mesh_level, builder=make)
        print('CHECK tetrahedra', sum(len(t) for t in gmsh.model.mesh.getElements(3)[1]), 'length', round(end, 3), {k: len(v) for k, v in faces.items()}, 'cap', keep['cap'].tags)
        return (model, parts, faces, keep) if a.view3d else None
    solve('comb', case, a.mesh_level, a.frequencies, name=a.name, out=OUT, builder=make,
          note=dict(line=a.line, stub=a.stub, etch_per_edge_mm=a.etch, cap_pF=a.cap, esl_nH=a.esl, feed=FEED, xc=keep.get('xc')))


if __name__ == '__main__': main()
