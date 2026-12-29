"""Is a higher Dk a fair stand-in for rough copper and nickel in the comb coupler?

Same fabricated comb outline, mesh and open surroundings for every case; only the
FR4 Dk and the surface impedance of the copper faces change. From Frontend/emerge:
.\\.venv-emerge3\\Scripts\\python.exe -m half_wave.comb_roughness comb  CASE ...
.\\.venv-emerge3\\Scripts\\python.exe -m half_wave.comb_roughness 5     CASE ...   (plain track, 5 mm)
P1 input, P2 through, P3 coupled, P4 isolated.
"""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
import numpy as np
import psutil
import gmsh
import emerge as em
from emerge._emerge.physics.microwave.bcs.port_bcs import ModalPort
from emerge._emerge.physics.microwave.microwave_data import renormalise_s
from emerge._emerge.selection import FaceSelection
from coupon_10mm.roughness import nickel_on_copper, surface_impedance
from .comb_geometry import build as build_comb
from .geometry import DEFAULT, build as build_line
from .run import MESHES, mesh

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')
OUT = Path(__file__).parent/'results/comb_roughness'
TAND = .02
MESHES = dict(MESHES, comb_coarse=dict(trace=.18, edge=.055, port=.32, substrate=.65, resolution=.12),
              comb_fine=dict(trace=.14, edge=.034, port=.32, substrate=.7, resolution=.12))
# Dk, Rq in um of the track underside and of L2, nickel on top and side walls.
# 4.753 gives the plain track of coupon_10mm.roughness_line the same delay as 'rough'.
CASES = {'smooth4.753': (4.753, 0, 0, False), 'rough4.5': (4.5, 2.8, .6, True), 'smooth4.5': (4.5, 0, 0, False),
         'foil4.5': (4.5, 2.8, .6, False), 'nickel4.5': (4.5, 0, 0, True)}


def flat(tag, z):
    b = gmsh.model.getBoundingBox(2, tag)
    return abs(b[2]*1e3-z) < 1e-3 and abs(b[5]*1e3-z) < 1e-3


def prepare(what, case, level, extra=None, builder=build_comb):
    """Geometry, boundaries and mesh, exactly as they are solved. extra() may add parts before the mesh."""
    er, under, l2, nickel = CASES[case]
    p = dict(DEFAULT, width=.37, gap=.13, length=5.1, feed=1.5, feed_spacing=2.5, side_margin=6.565 if what == 'comb' else 4.,
             port_width=1.85, conductivity=5.8e7, lossy=True, er=er, tand=TAND, air=8., port_height=2.5)
    if what != 'comb':
        p.update(single_line=True, line_length=float(what))
    em.set_threads(8)
    model, metal, ground, sub, ports, info, air = (builder if what == 'comb' else build_line)(p, f'rough_{what}_{case}', return_air=True)
    if extra:
        extra()
    model.commit_geometry()
    bc = model.mw.bc
    for old in list(bc.oftype(ModalPort)):
        marker = old._signal_point
        bc.boundary_conditions.remove(old)
        bc.WavePort(old.selection, old.port_number, number_of_modes=1)._signal_point = marker
    copper = metal.material
    end = info['total_length']
    def at_end(t):
        b = gmsh.model.getBoundingBox(2, t)
        return b[3]*1e3 < 1e-3 or b[0]*1e3 > end-1e-3
    signal = [t for t in metal.boundary().tags if not at_end(t)]
    lower = [t for t in signal if flat(t, 0)]
    upper = [t for t in signal if t not in lower]
    top_l2 = [t for t in ground.boundary().tags if flat(t, -p['h'])]
    assert lower and upper and top_l2
    impedance = lambda rq: (lambda f: surface_impedance(f, rq*1e-6))
    bc.SurfaceImpedance(FaceSelection(lower), material=copper, impedance_function=impedance(under))
    bc.SurfaceImpedance(FaceSelection(top_l2), material=copper, impedance_function=impedance(l2))
    bc.SurfaceImpedance(FaceSelection(upper), material=copper, impedance_function=nickel_on_copper if nickel else impedance(0))
    excluded = metal.boundary()+ground.boundary()
    for port in ports:
        excluded = excluded+port.selection
    air_faces = (air.face('+z')+air.face('+y')+air.face('-y')+air.face('+x')+air.face('-x'))-excluded
    board_faces = (sub.face('+y')+sub.face('-y')+sub.face('+x')+sub.face('-x'))-excluded
    bc.AbsorbingBoundary(air_faces, order=1)
    edge = bc.AbsorbingBoundary(board_faces, order=1)
    edge.get_gamma = lambda k0: 1j*k0*np.sqrt(er*(1-1j*TAND))
    model.mw.assembler.settings.mw_cap_sp_col = False
    model.mw.assembler.settings.mw_cap_sp_single = False
    model.mw.set_basis_space(element_order=2)
    model.mw.set_frequency_range(5.3e9, 6.3e9, 11)
    mesh(model, metal, sub, ports, MESHES[level])
    faces = dict(underside=lower, top_and_sides=upper, L2=top_l2)
    return model, dict(metal=metal, ground=ground, board=sub, ports=ports, air=air), faces, end


def draw(model, parts, faces, nickel=False, ports=True):
    """Put the meshed model into EMerge's display, coloured by material; the air is left out."""
    show = model.display
    paint = lambda item, color, **look: show._plot.add_mesh(show.mesh(item), color=color, pbr=False, **look)
    paint(parts['ground'], '#c77b45')
    paint(parts['board'], '#8fae7f', opacity=.8)
    paint(parts['metal'], '#c77b45')
    if nickel:
        paint(FaceSelection(faces['top_and_sides']), '#b9c0c7')
    show._plot.add_mesh(show._volume_edges(parts['metal']), color='#333333', line_width=1.5)
    if ports:
        for i, port in enumerate(parts['ports'], 1):
            paint(port, '#0072b2', opacity=.35)
            show._plot.add_point_labels([show.mesh(port).center], [f'P{i}'],
                                        font_size=28, always_visible=True, shape_color='white', text_color='black')


def view(what, case, level):
    """Open the meshed model in EMerge's own viewer; nothing is solved."""
    model, parts, faces, _ = prepare(what, case, level)
    draw(model, parts, faces, nickel=CASES[case][3])
    model.display.show()


def solve(what, case, level, frequencies, extra=None, name=None, out=OUT, note=None, builder=build_comb):
    er, under, l2, nickel = CASES[case]
    model, _, faces, end = prepare(what, case, level, extra, builder)
    nodes = np.round(np.array(gmsh.model.mesh.getNodes()[1])*1e9)
    model.mw.frequencies = [f*1e9 for f in frequencies]
    solver = model.set_solver(em.solvers.Corvid)
    solver.set_options(rtol=1e-8, maxiter=400)
    start = time.perf_counter()
    grid = model.mw.run_sweep(nthreads=8, frequency_groups=1).scalar.grid
    s, z = np.asarray(grid.Smat), np.asarray(grid.Z0)
    s50 = renormalise_s(s, z, 50.)
    name = name or f'{what}_{case}_{level}'
    np.savez_compressed(out/f'{name}.npz', f=np.asarray(grid.freq).reshape(-1), Smat=s, Z0=z, Smat50=s50)
    meta = dict(what=what, case=case, Dk=er, tand=TAND, Rq_underside_um=under, Rq_L2_um=l2, nickel=nickel, mesh=level, **(note or {}),
                tetrahedra=sum(len(t) for t in gmsh.model.mesh.getElements(3)[1]), mesh_sha256=hashlib.sha256(nodes.tobytes()).hexdigest(),
                solve_seconds=time.perf_counter()-start, peak_RAM_GB=psutil.Process().memory_info().peak_wset/1e9, reciprocity=float(abs(s50-s50.transpose(0, 2, 1)).max()),
                largest_singular_value=float(np.linalg.svd(s50, compute_uv=False)[:, 0].max()), length_mm=end,
                faces={k: len(v) for k, v in faces.items()})
    (out/f'{name}.json').write_text(json.dumps(meta, indent=1)+'\n', encoding='utf-8')
    print('DONE', json.dumps(meta), flush=True)
    for i, f in enumerate(frequencies):
        print('S', f, np.round(20*np.log10(abs(s50[i, :, 0])), 3), np.round(np.degrees(np.angle(s50[i, :, 0])), 3), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('what', help="'comb' or the length of a plain track in mm")
    parser.add_argument('cases', nargs='+', choices=CASES)
    parser.add_argument('--mesh-level', default='comb', choices=MESHES)
    parser.add_argument('--frequencies', nargs='+', type=float, default=[5.725, 5.8, 5.875])
    parser.add_argument('--view', action='store_true', help='only show the model, do not solve')
    args = parser.parse_args()
    if args.view:
        return view(args.what, args.cases[0], args.mesh_level)
    OUT.mkdir(parents=True, exist_ok=True)
    for case in args.cases:
        solve(args.what, case, args.mesh_level, args.frequencies)


if __name__ == '__main__':
    main()
