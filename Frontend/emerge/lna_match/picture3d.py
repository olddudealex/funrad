"""3D pictures of the meshed EMerge models: python -m lna_match.picture3d in|out"""
import sys
from pathlib import Path
import numpy as np, pyvista as pv
from . import model as M
OUT = Path(__file__).resolve().parents[3]/'Notes/FunRad/images/lna'
side = sys.argv[1]; w, l = dict(out=(1.8, 3.4)).get(side, (1.6, .8)); word = dict(out='output').get(side, 'input')
sys.argv = ['x', 'picture', '--side', side, '--w', str(w), '--l', str(l), '--view3d']
sim, parts, faces, keep = M.main(); show = sim.display; mm = lambda s: s.scale(1e3, inplace=False); end = keep['end']; x = M.FEED


def scene(name, mesh, cam, size, labels, scale):
    p = pv.Plotter(off_screen=True, window_size=size); p.set_background('white'); p.enable_anti_aliasing('ssaa')
    p.add_mesh(mm(show.mesh(parts['ground'])), color='#c77b45', lighting=True, ambient=.3)
    p.add_mesh(mm(show.mesh(parts['board'])), color='#9dbb8c', lighting=True, ambient=.35, show_edges=mesh, edge_color='#7d966f', line_width=1)
    p.add_mesh(mm(show.mesh(parts['metal'])), color='#d98a4e', show_edges=mesh, edge_color='#5b4a3a', line_width=1, lighting=True, ambient=.35)
    p.add_mesh(mm(show.mesh(keep['cap'])).translate((0, 0, .02), inplace=False), color='#2f2f2f')
    if labels:
        for port in parts['ports']: p.add_mesh(mm(show.mesh(port)), color='#2a78d6', opacity=.35)
        pts, txt = zip(*labels); p.add_point_labels(np.array(pts), list(txt), font_size=30, always_visible=True, shape_color='white', shape_opacity=.9, text_color='black', point_size=1, margin=6)
    p.camera_position = cam; p.camera.parallel_projection = True; p.camera.parallel_scale = scale; p.screenshot(str(OUT/name)); p.close(); print(name)


c = (end/2, 0, .3); lab = [((0, 0, 2.6), 'Port 1: LNA pin'), ((x+.5+l/2, w/2+.1, .1), 'Wide piece'), ((x+keep['xc'], .7, .1), '3.3 pF capacitor'), ((end, 0, 2.6), 'Port 2: '+('mixer side' if side == 'out' else 'antenna side'))]
if side == 'out': lab.append(((x+.5+l+M.CHOKE_X, -.85, .1), 'Pad of the choke'))
OUT.mkdir(parents=True, exist_ok=True)
scene(f'model_{word}_3d.png', False, [(end/2-7, -13, 11), c, (0, 0, 1)], (1700, 1000), lab, 4.3 if side == 'out' else 3.9)
m = x+(.5+keep['xc']+.8)/2; scene(f'model_{word}_mesh.png', True, [(m, 0, 20), (m, 0, 0), (0, 1, 0)], (1700, 800), None, 1.75 if side == 'out' else 1.4)
