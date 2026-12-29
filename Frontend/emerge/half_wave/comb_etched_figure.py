"""Picture of the two etched combs, from the meshed geometry that is solved.

.\\.venv-emerge3\\Scripts\\python.exe -m half_wave.comb_etched_figure
"""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pyvista as pv
import gmsh
from .comb_etched import CASES, check

OUT = Path(__file__).resolve().parents[3]/'Notes/FunRad/Frontend/Coupler/assets/deembedding/couplers_2026_12_13/etched_shapes.png'
TITLES = dict(drawn='As drawn: 100 µm', straight='Straight sides: 75 µm', sloped='Sloping sides: 75 µm top, 100 µm bottom')


def surface(tags):
    ids, xyz, _ = gmsh.model.mesh.getNodes()
    index = np.zeros(int(ids.max())+1, int)
    index[ids.astype(int)] = np.arange(len(ids))
    tri = np.concatenate([index[np.array(gmsh.model.mesh.getElementsByType(2, t)[1], int)].reshape(-1, 3) for t in tags])
    return pv.PolyData(xyz.reshape(-1, 3)*1e3, np.c_[np.full(len(tri), 3), tri].ravel())


def main():
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.6))
    for ax, case in zip(axes, ('drawn', 'straight', 'sloped')):
        assert case in CASES
        _, parts, _ = check(case, 'comb_coarse')
        copper = surface(parts['metal'].boundary().tags).clip_box((2.2, 3.75, -.75, .75, -1, 1), invert=False).extract_surface()
        p = pv.Plotter(off_screen=True, window_size=(1100, 900))
        p.set_background('white')
        p.add_mesh(pv.Box((2.2, 3.75, -.75, .75, -.05, 0)), color='#8fae7f')
        p.add_mesh(copper, color='#d08a55', smooth_shading=False)
        p.add_mesh(copper.extract_feature_edges(25, boundary_edges=False), color='#40230f', line_width=2)
        p.camera_position = [(4.05, -1.05, 1.15), (2.98, -.02, 0), (0, 0, 1)]
        p.camera.zoom(1.5)
        ax.imshow(p.screenshot(return_img=True))
        p.close()
        ax.set_title(TITLES[case], fontsize=11)
        ax.axis('off')
    fig.tight_layout()
    fig.savefig(OUT, dpi=130, facecolor='white')
    print(OUT)


if __name__ == '__main__':
    main()
