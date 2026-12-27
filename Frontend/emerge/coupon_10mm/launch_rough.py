"""Improved launch with rough copper and nickel, on the saved mesh of the smooth-copper run.

From Frontend/emerge:
python -m coupon_10mm.launch_rough WIDTH LENGTH --extra-length 0|7 [--pcb-er 4.5] [--copper rough|smooth] [--check]
Tolerances, each with its own mesh: [--mesh-profile finer] [--etch 0.0125] [--connector-gap 0.3] [--connector-y 0.15]
Only the surface impedance of the board copper changes, so the difference to the smooth run is not mesh noise.
Rq as in report 14: 2.8 um where foil is bonded to glass/epoxy with its rough side, 0.6 um on top of L2,
nickel on the outside of the top copper. New here: the faces of L2 and L3 towards the core also get 2.8 um (assumed),
because the field below the opening reaches L3. Vias, opening edges and connector stay smooth copper.
"""
import argparse
from dataclasses import replace
import gmsh
import numpy as np
from emerge._emerge.selection import FaceSelection
from . import connector_model as cm
from .roughness import nickel_on_copper, surface_impedance

FOIL, OXIDE = 2.8, .6         # Rq in um


def open_faces(pieces, prefixes):
    """{tag: (z0, z1) in mm} of the copper faces that touch air or FR4, without the cut at y=0."""
    metal = {t for p in pieces if 'PTFE' not in p.name for t in p.tags}
    out = {}
    for p in pieces:
        if not p.name.startswith(prefixes):
            continue
        for _, t in gmsh.model.getBoundary(p.dimtags, combined=False, oriented=False):
            t, b = abs(t), np.array(gmsh.model.getBoundingBox(2, abs(t)))/cm.MM
            if set(gmsh.model.getAdjacencies(2, t)[0]) <= metal or max(abs(b[1]), abs(b[4])) < 1e-3:
                continue
            out[t] = b[2], b[5]
    return out


def groups(pieces):
    flat = lambda faces, z: [t for t, (a, b) in faces.items() if abs(a-z) < 1e-3 and abs(b-z) < 1e-3]
    top = open_faces(pieces, ('F.Cu', 'Launch_ground'))
    l2, l3 = open_faces(pieces, ('In1.Cu',)), open_faces(pieces, ('In2.Cu',))
    under = flat(top, 0)
    out = dict(underside=under, outside=[t for t in top if t not in under], L2_top=flat(l2, -.2104),
               L2_core=flat(l2, -.2256), L3_core=flat(l3, -1.2906))
    assert all(out.values()), {k: len(v) for k, v in out.items()}
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('width', type=float)
    parser.add_argument('length', type=float)
    parser.add_argument('--extra-length', type=float, default=0.)
    parser.add_argument('--pcb-er', type=float, default=4.5)
    parser.add_argument('--copper', choices=('rough', 'smooth'), default='rough', help="'smooth' repeats the plain run as a check")
    parser.add_argument('--mesh-profile', choices=('refined', 'finer'), default='refined')
    parser.add_argument('--etch', type=float, default=0., help='mm lost at every copper edge of the launch and track')
    parser.add_argument('--connector-gap', type=float, default=.1, help='mm between connector and board edge')
    parser.add_argument('--connector-y', type=float, default=0., help='mm sideways; solves the full model')
    parser.add_argument('--old-ground', action='store_true', help="today's top ground, 1.35 mm from the pad")
    parser.add_argument('--mesh-only', action='store_true')
    parser.add_argument('--check', action='store_true', help='only report the selected faces')
    a = parser.parse_args()
    half = not a.connector_y
    tag = ''.join(f'_{k}{v:g}'.replace('.', 'p') for k, v, old in (('etch', a.etch, 0), ('gap', a.connector_gap, .1), ('side', a.connector_y, 0)) if v != old)
    cm.CONNECTOR = replace(cm.CONNECTOR, rear_gap=a.connector_gap)
    extra = f'_plus{a.extra_length:g}mm'.replace('.', 'p') if a.extra_length else ''
    cm.OUT = cm.HERE/f'preview_coax_open_{a.width:g}x{a.length:g}mm{extra}_stitched{"" if a.old_ground else "_ground0p5"}{"_half" if half else ""}{tag}_mesh_{a.mesh_profile}'
    cm.MESH_MM = {'refined': cm.REFINED_MESH_MM, 'finer': cm.FINER_MESH_MM}[a.mesh_profile].copy()
    # The L2 opening grows by the etched amount on both sides and at its inner end.
    model, pcb, signal, pieces, ports, report = cm.build((a.width+2*a.etch, a.length+a.etch), 'taper', cm.LAUNCH_FREQUENCIES_GHZ,
                                                         f'_launch5_mesh_{a.mesh_profile}', False, a.pcb_er, a.extra_length, True, None if a.old_ground else .5, half,
                                                         a.etch, a.connector_y)
    if a.etch:
        report['result_stem'] = report['result_stem'].replace(f'{a.width+2*a.etch:g}x{a.length+a.etch:g}mm', f'{a.width:g}x{a.length:g}mm')
    faces = groups(pieces)
    for name, tags in faces.items():
        print(name, len(tags), 'faces', round(sum(gmsh.model.occ.getMass(2, t) for t in tags)/cm.MM**2, 2), 'mm2')
    if a.check:
        return
    report.update(mesh_profile=a.mesh_profile, etch_per_edge_mm=a.etch, connector_y_mm=a.connector_y)
    fresh = not (cm.OUT/'coupon_coax.msh').exists()
    if fresh:
        cm.mesh(model, pcb, signal, pieces, ports, report)
        print('meshed', report['tetrahedra'], flush=True)
    if a.mesh_only:
        return
    copper, bc = signal.material, model.mw.bc
    rough = a.copper == 'rough'
    for name, tags in faces.items():
        rq = 0 if not rough else OXIDE if name == 'L2_top' else FOIL
        law = nickel_on_copper if rough and name == 'outside' else lambda f, rq=rq: surface_impedance(f, rq*1e-6)
        bc.SurfaceImpedance(FaceSelection(tags), material=copper, impedance_function=law)
    report.update(copper=a.copper, Rq_foil_um=FOIL if rough else 0, Rq_L2_top_um=OXIDE if rough else 0, nickel=rough)
    report['result_stem'] += f'{tag}_{a.copper}'
    if not fresh:
        cm.load_mesh(model, report)
    cm.solve(model, report)
    print(report['result_stem'], 'completed', flush=True)


if __name__ == '__main__':
    main()
