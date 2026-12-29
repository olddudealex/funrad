"""Compare the comb fingers of both coupon revisions in RAW phone photos.

Each comb is aligned to the drawn copper outline with an affine fit. The scale then
comes from the 0.2 mm finger pitch and the 0.5 mm track pitch, because over-etching
moves edges but not centres. Widths are taken row by row, halfway between the copper
and the darkest point beside it. RAW values are proportional to light, so blur does
not move this halfway point.

The absolute width depends on the light, so revision B is judged by its difference
to revision A, photographed in the same light. The microscope photo of revision A
gives the absolute reference.

    .venv/Scripts/python.exe -m reports.coupler_comb_photos

The DNG files are large. The needed parts are kept in raw_crops.npz and are used
when the DNG files are missing.
"""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.path import Path as Outline
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import least_squares
from .linear_dng import read

ROOT = Path(__file__).resolve().parents[3]
LAYOUT = ROOT/'Frontend/emerge/results_redesign/final51_copper9_e61849bc8c/layout.json'
PHOTOS = ROOT/'Notes/FunRad/images/Coupler Photo'
OUT = ROOT/'Notes/FunRad/Frontend/Coupler/assets/comb_photos'
DRAWN = dict(finger=100., slot=100., track=370., gap=130.)  # um
LEVELS = (.3, .5, .7)

# File, first row and column of the crop, then for the left and right comb the crop
# column of the finger next to the coupled line, of the outermost finger, and the row.
RAW = {
    'A1': ('Rev. A/20261226_185930.dng', 3990, 1110, (224, 139, 101), (746, 832, 106)),
    'A2': ('Rev. A/20261226_185933.dng', 3990, 1110, (213, 127, 96), (727, 813, 103)),
    'B1': ('Rev. B/20261226_185802.dng', 3949, 1110, (193, 107, 100), (723, 809, 115)),
    'B2': ('Rev. B/20261226_185816.dng', 3976, 1110, (166, 78, 96), (699, 786, 106)),
}
CROP = (210, 960)
MICROSCOPE = ('Rev. A/Snapshot_20261013145205_94.png', (663, 401, 397))


def outline():
    data = json.loads(LAYOUT.read_text())
    centre = np.array([data['info']['total_x']/2, 0])
    return [np.asarray(p) - centre for p in data['polygons']]


POLYGONS = outline()
FINGERS = POLYGONS[8:14]                    # right comb, innermost first
CENTRES = np.array([(f[:, 0].min()+f[:, 0].max())/2 for f in FINGERS])


def crops():
    store = OUT/'raw_crops.npz'
    if all((PHOTOS/v[0]).exists() for v in RAW.values()):
        cut = {k: read(PHOTOS/v[0])[v[1]:v[1]+CROP[0], v[2]:v[2]+CROP[1]] for k, v in RAW.items()}
        np.savez_compressed(store, **{k: np.round(v*4095).astype(np.uint16) for k, v in cut.items()})
    return {k: v.astype(float)/4095 for k, v in np.load(store).items()}


def sample(channel, a, x, y):
    return map_coordinates(channel, [a[3]+a[4]*x+a[5]*y, a[0]+a[1]*x+a[2]*y], order=1, mode='nearest')


def align(channel, inner, outer, row):
    """Affine map from mm in the drawing to pixels. The left comb is turned by 180 degrees."""
    s = (outer-inner)/(CENTRES[-1]-CENTRES[0])
    a = np.array([inner-s*CENTRES[0], s, 0, row, 0, -s], float)
    x, y = np.meshgrid(np.arange(1.9, 4.9, .01), np.arange(-1., 1., .01))
    pts = np.c_[x.ravel(), y.ravel()]
    mask = np.zeros(x.shape, bool)
    for p in POLYGONS:
        mask |= Outline(p).contains_points(pts).reshape(x.shape)
    step = np.array([10, 30, 30, 10, 30, 30])
    for blur in (6, 2, 1):
        want = gaussian_filter(mask.astype(float), blur)
        basis = np.c_[want.ravel(), np.ones(want.size)]

        def miss(q):
            got = gaussian_filter(sample(channel, a+q*step, x, y), blur/2).ravel()
            fit = np.linalg.lstsq(basis, got, rcond=None)[0]
            return (got-basis@fit)/abs(fit[0])
        a = a+least_squares(miss, np.zeros(6), loss='soft_l1', f_scale=.2, diff_step=1e-2).x*step
    return a


def edges(u, v, centre, half, level, reach):
    top = np.percentile(v[abs(u-centre) < half*.6], 75)
    out = []
    for side in (-1, 1):
        d = side*(u-centre)
        order = np.argsort(d)
        d, w = d[order], v[order]
        near = (d > 0) & (d < half+reach)
        d, w = d[near], w[near]
        j = np.argmin(w)
        cut = w[j]+level*(top-w[j])
        while w[j] < cut:
            j -= 1
        out.append(centre+side*np.interp(cut, [w[j+1], w[j]], [d[j+1], d[j]]))
    return out


def measure(g, a, level=.5):
    """Widths in um of six fingers, five slots, two tracks and their gap."""
    u = np.arange(CENTRES[0]-.17, CENTRES[-1]+.17, .002)
    rows = []
    for y in np.arange(-.15, .151, .02):
        v = np.mean([sample(g, a, u, np.full_like(u, y+d)) for d in (-.006, 0, .006)], 0)
        rows.append([edges(u, v, c, .05, level, .06) for c in CENTRES])
    rows = np.array(rows)
    kx = 200/np.mean([np.polyfit(range(6), r, 1)[0] for r in rows.mean(2)])
    y = np.arange(-.7, .7, .002)
    cols = []
    for x in np.arange(.6, 2.4, .05):
        v = np.mean([sample(g, a, np.full_like(y, x+d), y) for d in (-.02, -.01, 0, .01, .02)], 0)
        cols.append([edges(y, v, c, .185, level, .065) for c in (-.25, .25)])
    cols = np.array(cols)
    ky = 500/np.median(np.diff(cols.mean(2)))
    return dict(finger=np.median(np.diff(rows)[..., 0], 0)*kx, slot=np.median(rows[:, 1:, 0]-rows[:, :-1, 1], 0)*kx,
                track=np.median(np.diff(cols)[..., 0], 0)*ky, gap=np.median(cols[:, 1, 0]-cols[:, 0, 1])*ky,
                px_per_mm=abs(a[1])*1000/kx)


def rim(g, a):
    """Darkest point beside each finger against the middle of the slot, relative to the copper."""
    u = np.arange(0, .1, .005)
    out = []
    for i in range(5):
        v = np.mean([sample(g, a, CENTRES[i]+.0+u, np.full_like(u, y)) for y in np.arange(-.15, .151, .02)], 0)
        w = np.mean([sample(g, a, CENTRES[i+1]-u, np.full_like(u, y)) for y in np.arange(-.15, .151, .02)], 0)
        middle, top = (v[-1]+w[-1])/2, max(v[0], w[0])
        out += [(middle-v.min())/(top-middle), (middle-w.min())/(top-middle)]
    return float(np.mean(out))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    images = crops()
    image = np.asarray(Image.open(PHOTOS/MICROSCOPE[0]).convert('RGB')).astype(float)
    a = align(image[..., 1], *MICROSCOPE[1])
    ref = {q: float(np.mean(v)) for q, v in measure(image[..., 1], a).items()}
    Image.open(PHOTOS/MICROSCOPE[0]).convert('RGB').crop((0, 0, 2625, 830)).save(OUT/'microscope_rev_a.png')
    print('microscope A', {k: round(v, 1) for k, v in ref.items()})
    out, maps = {}, {}
    for name, g in images.items():
        for side, start in zip(('left', 'right'), RAW[name][3:]):
            a = maps[name, side] = align(g[..., 1], *start)
            r = {(c, lev): measure(g[..., c], a, lev) for c in (1, 2) for lev in LEVELS}
            out[f'{name} {side}'] = dict(
                finger_um=r[1, .5]['finger'].tolist(), px_per_mm=float(r[1, .5]['px_per_mm']), rim=rim(g[..., 1], a),
                **{f'{q}_mean_um': {f'{"RGB"[c]} {lev}': float(np.mean(v[q])) for (c, lev), v in r.items()} for q in DRAWN})
            d = out[f'{name} {side}']
            print(name, side, np.round(d['finger_um']), {q: round(d[f'{q}_mean_um']['G 0.5']) for q in DRAWN},
                  f"{d['px_per_mm']:.0f} px/mm, rim {d['rim']:.2f}")
    change = {}
    for q in DRAWN:
        every = {key: {side: np.mean([out[f'B{i} {side}'][f'{q}_mean_um'][key]-out[f'A{i} {side}'][f'{q}_mean_um'][key] for i in (1, 2)])
                       for side in ('left', 'right')} for key in out['A1 left'][f'{q}_mean_um']}
        flat = [v for d in every.values() for v in d.values()]
        change[q] = dict(mean_um=float(np.mean(flat)), min_um=float(min(flat)), max_um=float(max(flat)))
        print(f"B minus A, {q}: {change[q]['mean_um']:+.0f} um, range {change[q]['min_um']:+.0f} to {change[q]['max_um']:+.0f}")
    (OUT/'comb_photos.json').write_text(json.dumps(dict(
        drawn_um=DRAWN, microscope_rev_a_um=ref, change_b_minus_a=change, photos={k: v[0] for k, v in RAW.items()}, combs=out), indent=1))
    figure(images, maps, out)


def figure(images, maps, out):
    colors = {'A': '#257de0', 'B': '#f47230'}
    fig = plt.figure(figsize=(12, 9.4))
    grid = fig.add_gridspec(2, 1, height_ratios=(2.5, 1.2), hspace=.2)
    top = grid[0].subgridspec(2, 2, hspace=.17, wspace=.04)
    x, y = np.meshgrid(np.arange(2.75, 4.42, .0025), np.arange(-.45, .4501, .0025))
    extent = (x.min(), x.max(), y.min(), y.max())
    for row, side in enumerate(('left', 'right')):
        for col, (name, title) in enumerate((('A2', 'Rev A (OSP)'), ('B2', 'Rev B (ENIG)'))):
            g, a = images[name], maps[name, side]
            rgb = np.dstack([sample(g[..., c], a, x, y) for c in range(3)])
            ax = fig.add_subplot(top[row, col])
            ax.imshow(np.clip(rgb/np.percentile(rgb, 97), 0, 1)**(1/2.2), extent=extent, origin='lower')
            for p in POLYGONS:
                q = np.r_[p, p[:1]]
                ax.plot(q[:, 0], q[:, 1], color='#0050ff', lw=1.1)
            ax.set(xlim=extent[:2], ylim=extent[2:], xticks=[], yticks=[])
            ax.set_title(f'{title}, {side} comb', loc='left', fontsize=11)
            ax.plot([2.8, 3.0], [-.4, -.4], color='white', lw=5, solid_capstyle='butt')
            ax.plot([2.8, 3.0], [-.4, -.4], color='black', lw=2.5, solid_capstyle='butt')
            ax.text(3.02, -.4, '0.2 mm', va='center', fontsize=9, bbox=dict(fc='white', ec='none', pad=1.5))
    ax = fig.add_subplot(grid[1])
    for rev in 'AB':
        for side, marker in (('left', 'o'), ('right', 's')):
            w = np.mean([out[f'{rev}{i} {side}']['finger_um'] for i in (1, 2)], 0)
            ax.plot(range(6), w, color=colors[rev], marker=marker, ms=7, lw=1.8, label=f'Rev {rev}, {side} comb')
    ax.set(xlim=(-.2, 5.2), ylim=(30, 100), ylabel='Bright width, µm', xticks=range(6))
    ax.set_xticklabels(['1\n(next to the coupled line)', '2', '3', '4', '5', '6\n(outermost)'])
    ax.set_title('Bright width of each finger, average of two photos', loc='left', fontsize=11)
    ax.grid(axis='y', color='#e5e5e5', lw=.8)
    ax.spines[['top', 'right']].set_visible(False)
    ax.legend(frameon=False, loc='center left', bbox_to_anchor=(1, .5), fontsize=9.5)
    fig.savefig(OUT/'comb_photos.png', dpi=140, facecolor='white', bbox_inches='tight')


if __name__ == '__main__':
    main()
