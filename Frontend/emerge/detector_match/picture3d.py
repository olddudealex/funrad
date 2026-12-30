"""3D pictures of the meshed EMerge model: python -m detector_match.picture3d"""
import sys
from pathlib import Path
import numpy as np, pyvista as pv, gmsh
from . import model as M
from emerge._emerge.selection import FaceSelection
OUT = Path(__file__).resolve().parents[3]/'Notes/FunRad/images/power-detector'
sys.argv = ['x', 'picture', '--line', '3.9', '--stub', '1.9', '--view3d']
sim, parts, faces, keep = M.main(); show = sim.display; mm = lambda s: s.scale(1e3, inplace=False)
top = .035; edge = 1.9+M.SIDE; end = keep['end']
def scene(name, mesh, cam, size, labels, scale=1.):
    p = pv.Plotter(off_screen=True, window_size=size); p.set_background('white'); p.enable_anti_aliasing('ssaa')
    look = dict(show_edges=mesh, edge_color='#5b4a3a', line_width=1, lighting=True, ambient=.35)
    p.add_mesh(mm(show.mesh(parts['ground'])), color='#c77b45', lighting=True, ambient=.3)
    p.add_mesh(mm(show.mesh(parts['board'])), color='#9dbb8c', lighting=True, ambient=.35, show_edges=mesh, edge_color='#7d966f', line_width=1)
    p.add_mesh(mm(show.mesh(parts['metal'])), color='#d98a4e', **look)
    p.add_mesh(mm(show.mesh(keep['cap'])).translate((0, 0, .02), inplace=False), color='#2f2f2f')
    if labels:
        for port in parts['ports']: p.add_mesh(mm(show.mesh(port)), color='#2a78d6', opacity=.35)
        pts, txt = zip(*labels); p.add_point_labels(np.array(pts), list(txt), font_size=30, always_visible=True, shape_color='white', shape_opacity=.9, text_color='black', point_size=1, margin=6)
    p.camera_position = cam; p.camera.parallel_projection = True; p.camera.parallel_scale = scale
    p.screenshot(str(OUT/name)); p.close(); print(name)
x = M.FEED; c = (end/2, 0, .3)
scene('model_3d.png', False, [(end/2-7, -13, 11), c, (0, 0, 1)], (1700, 1000), [((0, 0, 2.6), 'Port 1: chip side'), ((x+3.9, 2.3, .1), 'Open stubs'), ((x+2, -.3, .1), 'Line'), ((x+keep['xc'], -.7, .1), '3.3 pF capacitor'), ((end, 0, 2.6), 'Port 2: attenuator side')], 4.3)
scene('model_mesh.png', True, [(x+3.6, 0, 20), (x+3.6, 0, 0), (0, 1, 0)], (1700, 1000), None, 2.4)
