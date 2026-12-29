"""Pictures from the STL files written by concept.py:  python render.py <stl folder>"""
import sys, os, numpy as np, pyvista as pv, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch
D = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
C = dict(kit_base='#5b7fa6', kit_lid='#7fa3c7', kit='#3f7d4e', som='#8fbf8a', fmc='#333333', link='#c0392b', erf='#333333', spacers='#d4a92a', frontend='#2e8b6f',
         rf_plate='#aeb4bd', rf_frame='#c9ccd1', pad='#e58fb1', rf_lid='#dfe2e6', lower_box='#b9bec6', zynq_board='#7a4fa3', ethernet='#8a8f98', power='#333333')
V1 = ['kit_base', 'kit', 'som', 'fmc', 'link', 'spacers', 'erf', 'kit_lid', 'rf_plate', 'pad', 'frontend', 'rf_frame', 'rf_lid']
V2 = ['lower_box', 'zynq_board', 'ethernet', 'power', 'erf', 'rf_plate', 'pad', 'frontend', 'rf_frame', 'rf_lid']
M = {n: pv.read(os.path.join(D, n+'.stl')) for n in C}
E = {n: m.extract_feature_edges(35, boundary_edges=False, manifold_edges=False) for n, m in M.items()}
def view(names, dz, cam, zoom):
    p = pv.Plotter(off_screen=True, window_size=(1400, 1400)); p.set_background('white')
    for n in names:
        t = (0, 0, dz.get(n, 0)); p.add_mesh(M[n].translate(t, inplace=False), color=C[n], specular=.2); p.add_mesh(E[n].translate(t, inplace=False), color='#222222', line_width=1)
    p.camera_position = cam; p.enable_parallel_projection(); p.reset_camera(); p.camera.zoom(zoom); im = p.screenshot(return_img=True); p.close()
    k = (im < 250).any(2); r = np.where(k.any(1))[0]; c = np.where(k.any(0))[0]; return im[r[0]:r[-1]+1, c[0]:c[-1]+1]
iso = [(420, -420, 330), (80, 55, 30), (0, 0, 1)]; back = [(-300, 480, 330), (80, 55, 30), (0, 0, 1)]; under = [(330, -420, -330), (80, 55, 30), (0, 0, 1)]
def sheet(fn, pics):
    fig, ax = plt.subplots(1, len(pics), figsize=(15, 9))
    for q, (t, im) in zip(np.atleast_1d(ax), pics): q.imshow(im); q.set_title(t, fontsize=13); q.axis('off')
    fig.tight_layout(); fig.savefig(os.path.join(HERE, fn), dpi=100, bbox_inches='tight'); plt.close(fig)
up = dict(rf_plate=85, pad=88, frontend=108, rf_frame=140, rf_lid=170)
sheet('kit_version.png', [('Taken apart', view(V1, dict(up, kit_base=-45, kit_lid=52, fmc=14, link=20, erf=20, spacers=20), iso, .95)), ('Closed: 170 x 136 x 48 mm', view(V1, {}, iso, .95))])
sheet('radar_version.png', [('Taken apart', view(V2, dict(rf_plate=50, pad=53, frontend=73, rf_frame=105, rf_lid=135, lower_box=-35, zynq_board=8, ethernet=8, power=8, erf=8), iso, .95)), ('Closed: 117 x 135 x 38 mm, seen from the back', view(V2, {}, back, .95))])
RF = ['rf_plate', 'pad', 'frontend', 'rf_frame', 'rf_lid']
top = [(66, 55, 400), (66, 55, 30), (0, 1, 0)]
sheet('rf_box.png', [('The three aluminium parts', view(RF, dict(rf_plate=-25, pad=-23, rf_frame=35, rf_lid=70), iso, .95)), ('Lid open, from the top: TX right of the wall, RX left', view(RF[:-1], {}, top, .95))])

def sec(q, n, x):
    s = M[n].slice(normal='x', origin=(x, 0, 0))
    if s.n_points == 0: return
    s = s.strip(join=True); L = s.lines; i = 0; v = []; c = []
    while i < len(L):
        k = L[i]; pt = s.points[L[i+1:i+1+k]][:, 1:]; i += k+1
        if k > 2: v += list(pt)+[pt[0]]; c += [Path.MOVETO]+[Path.LINETO]*(k-1)+[Path.CLOSEPOLY]
    if v: q.add_patch(PathPatch(Path(v, c), fc=C[n], ec='#222222', lw=.7))
fig, ax = plt.subplots(2, 1, figsize=(14, 10.5))
def lab(q, t, xy, to, ha='left'): q.annotate(t, xy, to, fontsize=10.5, ha=ha, va='center', arrowprops=dict(arrowstyle='-', lw=.8, color='#444444'))
for q, names, x, t in ((ax[0], V1, 66.5, 'Kit version'), (ax[1], V2, 66.5, 'Full radar: same RF box')):
    for n in names: sec(q, n, x)
    q.axhline(24.35, color='#c0392b', lw=.8, ls='--', zorder=0); q.set_xlim(-62, 172); q.set_ylim(-10, 45); q.set_aspect('equal'); q.set_yticks([]); q.set_title(t, fontsize=13)
    for s in ('top', 'left', 'right'): q.spines[s].set_visible(False)
    lab(q, 'flat lid', (-6, 38.5), (-24, 41), 'right'); lab(q, 'frontend PCB', (10, 30.2), (-24, 34), 'right'); lab(q, 'frame', (121, 34), (130, 38)); lab(q, 'flat base plate', (118, 25.4), (130, 24)); lab(q, 'thermal pad', (29, 27.9), (40, 42)); lab(q, 'interface plane', (-13, 24.35), (-24, 27), 'right'); lab(q, 'ERM8 / ERF8, 16 mm', (111, 28), (130, 31))
q = ax[0]; lab(q, 'printed lid', (2, 22.8), (-24, 20), 'right'); lab(q, 'Bora Lite on its adapter (height guessed)', (40, 13), (-14, 12), 'right'); lab(q, 'kit PCB', (4, .9), (-24, 3), 'right'); lab(q, 'printed base', (-3, -6), (-24, -5), 'right')
lab(q, 'link board', (117, 12.5), (130, 17)); lab(q, 'FMC, 10 mm', (115, 6), (130, 6))
q = ax[1]; lab(q, 'Zynq board', (2, 12.5), (-24, 15), 'right'); lab(q, 'Zynq, underside', (33, 11), (-24, 7), 'right'); lab(q, 'lower box (aluminium)', (0, 2.8), (-24, 0), 'right')
ax[1].set_xlabel('mm'); fig.tight_layout(); fig.savefig(os.path.join(HERE, 'sections.png'), dpi=100, bbox_inches='tight')
