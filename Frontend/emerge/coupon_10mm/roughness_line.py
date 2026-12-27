"""EMerge: our plain 0.37 mm track with rough copper, two lengths, one mesh each.

From Frontend/emerge: python -m coupon_10mm.roughness_line LENGTH_MM [CASE ...]
Half of the track is solved (magnetic wall). Rough: underside of the track and L2.
All cases share one mesh, so their differences are not mesh noise.
"""
import json
import sys
import time
import numpy as np
import gmsh
import emerge as em
from emerge._emerge.physics.microwave.bcs.port_bcs import ModalPort
from emerge._emerge.selection import FaceSelection
from .report_paths import HERE
from .roughness import nickel_on_copper, surface_impedance

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')
MM = 1e-3
H, W, T, SIDE, AIR = .2104, .37, .035, 3., 3.
GHZ = [5.8]
# (name, er, Rq in um or (track underside, L2) or 'HJ<um>' for EMerge's own roughness, finish on top and sides)
CASES = [('smooth 4.5', 4.5, 0, 'copper'), ('smooth 4.4', 4.4, 0, 'copper'), ('smooth 4.8', 4.8, 0, 'copper'),
         ('rough 0.5', 4.5, .5, 'copper'), ('rough 1', 4.5, 1., 'copper'), ('rough 2', 4.5, 2., 'copper'),
         ('EMerge 1', 4.5, 'HJ1', 'copper'), ('EMerge 2', 4.5, 'HJ2', 'copper'),
         ('rough 2.8', 4.5, 2.8, 'copper'), ('foil 2.8/0.6', 4.5, (2.8, .6), 'copper'),
         ('smooth ENIG', 4.5, 0, 'ENIG'), ('foil 2.8/0.6 ENIG', 4.5, (2.8, .6), 'ENIG')]


def build(length, er, rq, finish, mesh_file):
    em.cleanup()
    model = em.Simulation('Rough_line')
    air_mat, fr4 = em.Material(name='Air', er=1), em.Material(name='FR4', er=er, tand=.02)
    copper = em.Material(name='Copper', cond=5.8e7)
    em.geo.Box(length*MM, SIDE*MM, AIR*MM, position=(0, 0, 0), name='air').set_material(air_mat).prio_set(0)
    board = em.geo.Box(length*MM, SIDE*MM, H*MM, position=(0, 0, -H*MM), name='board').set_material(fr4).prio_set(10)
    track = em.geo.Box(length*MM, W/2*MM, T*MM, position=(0, 0, 0), name='track').set_material(copper).prio_set(20)
    model.mw.set_resolution(.12)
    model.mw.set_frequency(np.array(GHZ)*1e9)
    model.commit_geometry()

    def faces(test, tags=None):
        out = []
        for _, t in gmsh.model.getEntities(2) if tags is None else [(2, t) for t in tags]:
            b = np.array(gmsh.model.getBoundingBox(2, t))/MM
            if test(b[:3], b[3:]):
                out.append(t)
        assert out, 'no face found'
        return out
    tol = 1e-3
    solid = set(track.boundary().tags)
    flat = lambda axis, at: (lambda a, b: abs(a[axis]-at) < tol and abs(b[axis]-at) < tol)
    ends = [faces(flat(0, x)) for x in (0, length)]        # with the end of the track: the mode solver needs it
    under = faces(flat(2, 0), solid)
    outer = [t for t in solid if t not in under+faces(flat(1, 0), solid)+faces(flat(0, 0), solid)+faces(flat(0, length), solid)]
    ground = faces(flat(2, -H))
    bc = model.mw.bc
    for sides, value in zip((under, ground), rq if isinstance(rq, tuple) else (rq, rq)):
        if isinstance(value, str):
            rough = dict(surface_roughness=float(value[2:])*1e-6)
        else:
            rough = dict(impedance_function=lambda f, value=value: surface_impedance(f, value*1e-6))
        bc.SurfaceImpedance(FaceSelection(sides), material=copper, **rough)
    bc.SurfaceImpedance(FaceSelection(outer), material=copper,
                        **(dict(impedance_function=nickel_on_copper) if finish == 'ENIG' else {}))
    bc.PMC(FaceSelection([t for t in faces(flat(1, 0)) if t not in solid]))
    for number, x in enumerate((0, length), 1):
        port = bc.ModalPort(FaceSelection(ends[number-1]), number, modetype='TEM', mixed_materials=True)
        port.set_integration_line((x*MM, .05*MM, -H*MM), (x*MM, .05*MM, 0))
    if mesh_file.exists():
        gmsh.merge(str(mesh_file))
        model.mesh._pre_update(model.mesher._get_periodic_bcs())
        model.mesh.exterior_face_tags = model.mesher.domain_boundary_face_tags
        model.state.store_geometry_data()
    else:
        model.mesher.set_domain_size(board, .24*MM)
        model.mesher.set_boundary_size(track, .042*MM, growth_rate=1.3, max_size=.7*MM)
        model.generate_mesh()
        gmsh.write(str(mesh_file))
    return model


def main():
    length = float(sys.argv[1])
    out = HERE/'preview_roughness'
    out.mkdir(exist_ok=True)
    mesh_file = out/f'line_{length:g}mm.msh'
    result = HERE/f'result_roughness_line_{length:g}mm.json'
    rows = {}
    if sys.argv[2:] and mesh_file.exists():     # add cases to an earlier run on the same mesh
        rows = json.loads(result.read_text(encoding='utf-8'))
    else:
        mesh_file.unlink(missing_ok=True)       # made by this script only
    wanted = sys.argv[2:]                       # optional: only these cases
    for name, er, rq, finish in [c for c in CASES if not wanted or c[0] in wanted]:
        start = time.perf_counter()
        model = build(length, er, rq, finish, mesh_file)
        for port in model.mw.bc.oftype(ModalPort):          # iterative search: much faster than the dense default
            model.mw.modal_analysis(port, nmodes=1, direct=False, TEM=True, target_neff=1.83, freq=GHZ[0]*1e9)
        grid = model.mw.run_sweep(parallel=False, frequency_groups=1).scalar.grid
        s, z = np.asarray(grid.Smat), np.asarray(grid.Z0)
        rows[name] = dict(er=er, rq=rq, finish=finish, f_GHz=GHZ, S=[[[[v.real, v.imag] for v in r] for r in m] for m in s],
                          port_Z=[[v.real, v.imag] for v in z.ravel().astype(complex)],
                          tetrahedra=sum(len(t) for t in gmsh.model.mesh.getElements(3)[1]), seconds=time.perf_counter()-start)
        print(name, 'S21', s[0, 1, 0], 'S11', abs(s[0, 0, 0]), 'Z', z.ravel()[:2], rows[name]['tetrahedra'], round(rows[name]['seconds'], 1), flush=True)
        result.write_text(json.dumps(rows, indent=1)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
