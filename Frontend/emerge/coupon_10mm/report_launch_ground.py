"""Figures and numbers of the new launch for Coupon report 13, section "A better launch".

Run from Frontend/emerge: python -m coupon_10mm.report_launch_ground
--mesh-views also redraws the 3-D and mesh pictures from the saved FEM mesh.
No EM solve; it does not write the note.
"""
import argparse
import hashlib
import json
import tempfile
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Patch, Polygon, Rectangle
from .compare_launch_tolerance import CASES as CHECKS, db, launch
from .compare_launch_width import launch as smooth_launch
from .launch_extraction import PAD_CENTRE_LENGTH, coupon, saved
from .report_line_parameters import smith_grid
from .report_paths import HERE, REPORTS
from reports.coupler_core_figures import INK, NOTE, style

OUT = REPORTS/'assets/launch'
BEST = (2., 5.65, .5)
VIA_Y = 1.45                        # centre of the added via row, mm from the track centre
SIGNAL, GROUND, L2, METAL, NEW = '#d9a441', '#b8c4cc', '#7f93a0', '#5b6770', '#7a3fb0'
FR4 = '#e3efe4'
COLOURS = {'today': '#d55e00', 'new': '#009e73'}
CASES = [('today', "today's launch (revision B)", "today's launch"), ('new', 'new launch', 'as designed')]


def folder(width, length, gap=None, extra=''):
    ground = f'_ground{gap:g}'.replace('.', 'p') if gap else ''
    return HERE/f'preview_coax_open_{width:g}x{length:g}mm{extra}_stitched{ground}_half_mesh_refined'


def plan(ax, width, length, gap):
    """Top view of one launch: real dimensions in mm, L2 opening seen through the board."""
    ax.add_patch(Rectangle((0, -3.6), 9, 7.2, fc=FR4, ec=METAL, lw=1))
    ax.add_patch(Rectangle((-1.6, -3.25), 1.5, 6.5, fc='#d5dade', ec=METAL, lw=1))
    for side in (-1, 1):
        inner = .6+gap
        ax.add_patch(Rectangle((.28, min(side*inner, side*3.15)), (6.27 if gap < 1 else 5.08)-.28, 3.15-inner,
                               fc=GROUND, ec=NEW if gap < 1 else METAL, lw=2 if gap < 1 else .8, zorder=2))
        ax.add_patch(Rectangle((-.1, side*2.55-.45), 4, .9, fc='none', ec=METAL, lw=.8, ls=':', zorder=4))
        for x in (1.08, 2.68, 4.28):
            ax.add_patch(Circle((x, side*2.55), .15, fc='white', ec=INK, lw=.8, zorder=5))
        if gap < 1:
            for x in np.linspace(.68, 5.88, 7):
                ax.add_patch(Circle((x, side*VIA_Y), .15, fc=NEW, ec=NEW, zorder=5))
    ax.add_patch(Polygon([(.28, .6), (5.08, .6), (6.27, .185), (9, .185), (9, -.185), (6.27, -.185), (5.08, -.6), (.28, -.6)],
                         fc=SIGNAL, ec='#8a6420', lw=.8, zorder=3))
    ax.add_patch(Rectangle((-.1, -.45), 4, .9, fc='#f1dfb4', ec='#8a6420', lw=.8, zorder=4))
    ax.plot([0, .28+length, .28+length, 0], [width/2, width/2, -width/2, -width/2], color=NEW if length > 4.8 else INK, lw=2, ls='--', zorder=6)
    ax.annotate('', (.28, -4.1), (.28+length, -4.1), arrowprops=dict(arrowstyle='<->', color=INK))
    ax.text(.28+length/2, -4.35, f'L2 opening {width:.1f} × {length:g} mm', ha='center', va='top')
    ax.annotate('', (7.2, .6), (7.2, .6+gap), arrowprops=dict(arrowstyle='<->', color=INK, shrinkA=0, shrinkB=0))
    for y in (.6, .6+gap):
        ax.plot([5.2, 7.35], [y, y], color=NOTE, lw=.7, zorder=1.5)
    ax.text(7.45, .6+gap/2, f'{gap:g} mm', va='center')
    ax.text(8.95, -.35, 'track', ha='right', va='top')
    ax.set(xlim=(-1.8, 9.2), ylim=(-5, 3.8), aspect='equal')
    ax.axis('off')


def section(ax, width, gap):
    """Cut across the middle of the pad; true scale."""
    ax.add_patch(Rectangle((-3.6, -1.5512), 7.2, 1.5512, fc=FR4, ec='none'))
    ax.add_patch(Rectangle((-.6, 0), 1.2, .05, fc=SIGNAL, ec='none', zorder=3))
    ax.add_patch(Circle((0, .485), .45, fc='#f1dfb4', ec='#8a6420', lw=.8, zorder=4))
    for z, half in ((-.23, width/2), (-1.31, 0), (-1.5512, 0)):
        for side in (-1, 1):
            ax.add_patch(Rectangle((min(side*half, side*3.6), z), 3.6-half, .045, fc=L2, ec='none', zorder=3))
    for side in (-1, 1):
        inner = .6+gap
        ax.add_patch(Rectangle((min(side*inner, side*3.15), 0), 3.15-inner, .05, fc=NEW if gap < 1 else L2, ec='none', zorder=3))
        ax.add_patch(Rectangle((side*2.55-.45, .05), .9, .9, fc='#d5dade', ec=METAL, lw=.8))
        ax.add_patch(Rectangle((side*2.55-.45, -2.45), .9, .9, fc='#d5dade', ec=METAL, lw=.8))
        for y, colour in ((2.55, L2),)+(((VIA_Y, NEW),) if gap < 1 else ()):
            ax.add_patch(Rectangle((side*y-.15, -1.55), .3, 1.55, fc=colour, ec='none', alpha=.75, zorder=2))
    for z, name in ((0, 'top'), (-.23, 'L2'), (-1.31, 'L3'), (-1.58, 'bottom')):
        ax.text(3.7, z, name, va='center', fontsize=9)
    ax.text(0, 1.0, 'pin', ha='center', fontsize=9)
    ax.set(xlim=(-3.8, 4.6), ylim=(-2.55, 1.35), aspect='equal')
    ax.axis('off')


def geometry_figure():
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 8.6), constrained_layout=True, height_ratios=(1.75, 1))
    for column, (name, width, length, gap) in enumerate((("Today's launch (revision B)", 2.8, 4.8, 1.35), ('New launch', *BEST))):
        plan(axes[0, column], width, length, gap)
        section(axes[1, column], width, gap)
        axes[0, column].set_title(name+': top view')
        axes[1, column].set_title('Cut across the pad')
    handles = [Patch(fc=SIGNAL, label='signal copper'), Patch(fc=GROUND, ec=METAL, label='top ground'),
               Patch(fc='#f1dfb4', ec='#8a6420', label='connector pin'), Patch(fc='#d5dade', ec=METAL, label='connector body, legs (dotted in top view)'),
               Line2D([], [], color=INK, lw=2, ls='--', label='opening in L2'),
               Line2D([], [], color='none', marker='o', mfc='white', mec=INK, label='existing ground via'),
               Patch(fc=NEW, label='changed or new')]
    fig.legend(handles=handles, loc='outside lower center', ncols=4)
    fig.savefig(OUT/'improved_geometry.png', dpi=150, facecolor='white')
    plt.close(fig)


def result_figure(results):
    fig, axes = plt.subplots(2, 2, figsize=(12.5, 9), constrained_layout=True)
    panels = [(axes[0, 0], 'S22', 'S22 (e11): reflection seen from the track', (-65, -8)),
              (axes[0, 1], 'S11', 'S11: reflection seen from the cable', (-65, -8)),
              (axes[1, 0], 'S21', 'S21: one pass through the launch', (-.6, 0))]
    for ax, key, title, limits in panels:
        for name, label, _ in CASES:
            r = results[name]
            ax.plot(r['f']/1e9, db(r[key]), 'o-', color=COLOURS[name], lw=2.4, ms=6, label=label)
        style(ax, 'dB', limits)
        ax.set_title(title)
        if key != 'S21':
            ax.axhline(-30, color=NOTE, lw=1, ls='--')
            ax.text(6.28, -29.6, 'target', ha='right', va='bottom', color=NOTE, fontsize=9)
    ax = axes[1, 1]
    smith_grid(ax, zoom=True)
    k = 2
    for name, label, _ in CASES:
        z = results[name]['S22']
        ax.plot(z.real, z.imag, '-', color=COLOURS[name], lw=2)
        ax.plot(z[k].real, z[k].imag, '*', ms=16, color=COLOURS[name], mec='white', mew=1, zorder=10)
    ax.add_patch(Circle((0, 0), 10**-1.5, fill=False, ec=NOTE, ls='--', lw=1))
    ax.text(0, -.04, '−30 dB', ha='center', va='top', color=NOTE, fontsize=9)
    ax.set(xlim=(-.25, .25), ylim=(-.21, .21), xlabel='Re', ylabel='Im')
    ax.set_title('S22 (e11), 5.4–6.2 GHz; stars: 5.8 GHz')
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc='outside lower center', ncols=2)
    fig.savefig(OUT/'improved_s_parameters.png', dpi=150, facecolor='white')
    plt.close(fig)


def coupler_limit(launches):
    """Directivity at 5.8 GHz of the simulated comb coupler behind each launch, perfect loads."""
    from reports.coupler_core import DEST, add_fixture, directivity
    from reports.coupler_solver_comparison import ASSETS
    z = np.load(ASSETS/'unshielded_emerge_network50.npz')
    core = z['Smat50'][np.argmin(abs(z['f']-5.8e9))]
    assert z['f'].max() > 1e9 and directivity(core[None]).min() > 20
    m = np.load(DEST/'core_extraction.npz')
    gamma = m['all_gamma'][np.argmin(abs(m['f']-5.8))]     # measured track
    rows = dict(no_launch=directivity(core[None])[0].tolist())
    for name, r in launches.items():
        e00, e11, t = r['S11'][2], r['S22'][2], r['S21'][2]**2
        rows[name] = dict(as_simulated=directivity(add_fixture(core, e00, e11, t, gamma)[None])[0].tolist(),
                          worst_phase=min(directivity(add_fixture(core, e00, abs(e11)*np.exp(1j*p), t, gamma)[None]).min()
                                          for p in np.linspace(0, 2*np.pi, 73)))
    return rows


def model_error(improved):
    """S22 at 5.8 GHz if the measured-minus-EMerge difference of today's launch also applied to the new one."""
    from .launch_extraction import simulated
    from reports.coupler_core import DEST
    m, sim = np.load(DEST/'core_extraction.npz'), simulated()
    measured = m['all_S22'][np.argmin(abs(m['f']-5.8))]
    out = {}
    for name, value in (('smooth, er 4.8', sim['S22'][np.argmin(abs(sim['f']-5.8e9))]), ('rough and nickel, er 4.5', launch("today's launch")['S22'][2])):
        d = measured-value
        out[name] = dict(difference=[d.real, d.imag], size=abs(d), new_launch_same_difference_dB=float(db(improved+d)),
                         new_launch_worst_phase_dB=float(db(abs(improved)+abs(d))))
    return out


def fem_surfaces(case):
    """{part name: surface mesh} of the solved half model, with its symmetry plane."""
    import gmsh
    from . import connector_model as cm
    from .view import surface_mesh
    width, length, gap = case
    cm.OUT = Path(tempfile.mkdtemp())                      # build() writes its own geometry files here
    model, pcb, signal, pieces, ports, _ = cm.build((width, length), 'taper', [5.8], '', False, 4.8, 0., True, gap, True)
    kept = [p for p in pieces if p._exists]
    metal = {t for p in kept if 'PTFE' not in p.name for t in p.tags}
    owner = {}
    for t in {t for _, t in gmsh.model.getEntities(3)}:
        owner[t] = 'metal' if t in metal else ('fr4' if t in pcb.tags else ('ptfe' if any(t in p.tags for p in kept) else 'air'))
    cut = {}
    for _, t in gmsh.model.getEntitiesInBoundingBox(-1, -1e-6, -1, 1, 1e-6, 1, 2):
        cut.setdefault(owner[gmsh.model.getAdjacencies(2, t)[0][0]], []).append(t)
    parts = {p.name: list(p.boundary().tags) for p in kept}
    parts['FR4'] = list(pcb.boundary().tags)
    gmsh.merge(str(folder(*case)/'coupon_coax.msh'))
    tags, xyz, _ = gmsh.model.mesh.getNodes()
    xyz, index = np.asarray(xyz).reshape(-1, 3)*1e3, {int(t): i for i, t in enumerate(tags)}
    surfaces = {n: surface_mesh(t, xyz, index) for n, t in parts.items()}
    return surfaces, {k: surface_mesh(t, xyz, index) for k, t in cut.items()}


def mesh_views():
    import pyvista as pv
    surfaces, cut = fem_surfaces(BEST)
    colour = {'metal': '#c9963a', 'fr4': '#8fc0a0', 'ptfe': '#efeadb', 'air': '#eef4fa'}

    def paint(plot, both, edges):
        for name, surface in surfaces.items():
            if name.startswith(('In2', 'B.Cu')) or 'PTFE' in name and both:
                continue
            tint = ('#8fc0a0' if name == 'FR4' else '#efeadb' if 'PTFE' in name else '#6d8aa0' if name.startswith('In1') else
                    '#7a3fb0' if name.startswith('Launch_ground') else '#aab4bb' if name.startswith('J') and 'pin' not in name and 'signal' not in name else '#d9a441')
            for mirrored in ((False, True) if both else (False,)):
                s = surface.reflect((0, 1, 0), point=(0, 0, 0)) if mirrored else surface
                plot.add_mesh(s, color=tint, opacity=.25 if name == 'FR4' else 1, show_edges=edges, edge_color='#33404a', line_width=1,
                              smooth_shading=False, ambient=.35)

    plot = pv.Plotter(off_screen=True, window_size=(1700, 1000))
    plot.set_background('white')
    paint(plot, True, False)
    plot.camera_position = [(17, -17, 15), (2.6, 0, .1), (0, 0, 1)]
    plot.enable_parallel_projection()
    plot.camera.parallel_scale = 5.4
    plot.screenshot(str(OUT/'improved_model.png'))
    plot.close()

    plot = pv.Plotter(off_screen=True, window_size=(1700, 850))
    plot.set_background('white')
    for name, surface in surfaces.items():
        if name.startswith(('F.Cu', 'Launch_ground', 'Ground_vias')):
            plot.add_mesh(surface, color='#7a3fb0' if name.startswith('Launch') else '#d9a441', opacity=1, show_edges=True,
                          edge_color='#26323a', line_width=1, ambient=.6)
    plot.camera_position = [(4.6, 1.6, 30), (4.6, 1.6, 0), (0, 1, 0)]
    plot.enable_parallel_projection()
    plot.camera.parallel_scale = 2.35
    plot.screenshot(str(OUT/'improved_mesh_top.png'))
    plot.close()

    plot = pv.Plotter(off_screen=True, window_size=(1700, 850))
    plot.set_background('white')
    for kind, surface in cut.items():
        plot.add_mesh(surface, color=colour[kind], show_edges=True, edge_color='#26323a', line_width=1, lighting=False)
    plot.camera_position = [(1.6, -30, .15), (1.6, 0, .15), (0, 0, 1)]
    plot.enable_parallel_projection()
    plot.camera.parallel_scale = 2.7
    plot.screenshot(str(OUT/'improved_mesh_cut.png'))
    plot.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mesh-views', action='store_true')
    args = parser.parse_args()
    geometry_figure()
    results = {name: launch(key) for name, _, key in CASES}
    result_figure(results)

    new = results['new']
    stem = 'result_coax_open_2x5.65mm_launch5_mesh_refined'
    _, middle = saved('_plus3p5mm_stitched_ground0p5_half_rough', stem)   # board length not used in the extraction
    predicted = np.column_stack(coupon(new['S11'], new['S22'], new['S21']**2, new['gamma'], PAD_CENTRE_LENGTH+.0035))
    rows = {name: launch(name) for name in CHECKS}
    rows |= {f'smooth copper, er {er:g}, opening {w:g} x {l:g} mm': smooth_launch(w, er, l) for er in (4.5, 4.8)
             for w, l in ((2.8, 5.6), (2.2, 5.6), (2., 5.6), (1.8, 5.6), (2., 5.65), (2., 5.7))}
    table = {name: dict(f_GHz=(r['f']/1e9).tolist(), S22_deg=np.degrees(np.angle(r['S22'])).tolist(),
                        **{key+'_dB': db(r[key]).tolist() for key in ('S11', 'S22', 'S21')}) for name, r in rows.items()}
    mesh = {}
    for level in ('refined', 'finer'):
        run = json.loads((HERE/f"{stem.replace('refined', level)}_stitched_ground0p5_half_rough.json").read_text(encoding='utf-8'))
        mesh[level] = {k: run[k] for k in ('tetrahedra', 'nodes', 'solve_seconds', 'element_order', 'mesh_targets_mm')}
    summary = dict(launches=table, holdout_max_error=np.abs(predicted-middle).max(axis=0).tolist(),
                   coupler_directivity_5p8=coupler_limit(results), model_error_5p8=model_error(new['S22'][2]), mesh=mesh,
                   source_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                                  sorted(HERE.glob('result_coax_open_2*_launch5_*_half*.npz'))+[Path(__file__)]})
    (OUT/'improved_metrics.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    for name, r in table.items():
        print(f"{name:48s} S22 {np.round(r['S22_dB'], 1)} S11 {np.round(r['S11_dB'], 1)} S21 {np.round(r['S21_dB'], 2)} {r['S22_deg'][2]:.0f} deg")
    print({k: summary[k] for k in ('holdout_max_error', 'coupler_directivity_5p8', 'model_error_5p8', 'mesh')})
    if args.mesh_views:
        mesh_views()


if __name__ == '__main__':
    main()
