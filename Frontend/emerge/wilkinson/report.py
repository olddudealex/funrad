"""Figures and table of the note 'Wilkinson Divider Options'. python -m wilkinson.report"""
import json
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from .designs import DESIGNS, PAD_X, PAD_Y, PITCH

HERE = Path(__file__).parent/'results'
OUT = Path(__file__).resolve().parents[3]/'Notes/FunRad/images/wilkinson'; OUT.mkdir(parents=True, exist_ok=True)
INK, SOFT, GRID = '#191919', '#666666', '#e4e4e4'
SHOW = [('f_today', 'A  Old part'), ('f_ring', 'B  Short ring'), ('f_fold', 'C  4 folds'), ('f_mini', 'D  6 folds'), ('r_bare', 'E  Classic, round')]
LINES = [('f_today', 'A  Old part', '#257de0', '-'), ('r_bare', 'E  Classic, 2.5 mm gap', '#f47230', '-')]
plt.rcParams.update({'font.family': 'Segoe UI', 'font.size': 10, 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.edgecolor': GRID})


def load(name):
    j = json.loads((HERE/f'{name}.json').read_text()); d = np.load(HERE/f'{name}.npz')
    s = {k: v for k, v in j['set'].items()}
    if 'legs' in s: s['legs'] = int(s['legs'])
    db = lambda a, b: 20*np.log10(abs(d['Smat50'][:, a-1, b-1]))
    f = np.asarray(d['f'], float); f = f/1e9 if f.max() > 1e3 else f
    return dict(j=j, f=f, geo=DESIGNS[j['design']](**s), S11=db(1, 1), S21=db(2, 1), S31=db(3, 1), S22=db(2, 2), S32=db(3, 2))


def outlines(data):
    fig, ax = plt.subplots(figsize=(13, 4.6)); x = 0
    for name, label in SHOW:
        g = data[name]['geo']; w, h = g['size']
        for x0, y0, x1, y1 in g['rects']: ax.add_patch(Rectangle((x+x0, y0), x1-x0, y1-y0, fc='#d08a3c', ec='none'))
        for q in g['polys']() if 'polys' in g else (): ax.add_patch(Polygon([(x+u, v) for u, v in q], fc='#d08a3c', ec='none'))
        for s in (-1, 1): ax.add_patch(Rectangle((x+g['xr']-PAD_X/2, s*PITCH/2-PAD_Y/2), PAD_X, PAD_Y, fc='#9a9a9a', ec='none'))
        ax.add_patch(Rectangle((x+g['xr']-.25, -.5), .5, 1., fc='#2b2b2b', ec='none'))
        ax.text(x+w/2, 5.0, label, ha='center', weight='bold'); ax.text(x+w/2, 4.5, f'{w:.1f} × {h:.1f} mm = {w*h:.0f} mm²', ha='center', color=SOFT)
        x += max(w, 2.6)+2.4
    ax.plot([0, 2], [-4.5, -4.5], color=INK, lw=2); ax.text(1, -4.4, '2 mm', ha='center', va='bottom', color=SOFT)
    ax.set_xlim(-.6, x-1.3); ax.set_ylim(-4.7, 5.5); ax.set_aspect('equal'); ax.axis('off')
    fig.savefig(OUT/'wilkinson_outlines.png', dpi=170, bbox_inches='tight'); plt.close(fig)


def curves(data):
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.9), layout='constrained')
    for ax, key, title in zip(axes, ('S11', 'S32', 'S21'), ('Input reflection S11', 'Isolation of the outputs S32', 'Transmission S21 (ideal −3 dB)')):
        for name, label, c, ls in LINES: ax.plot(data[name]['f'], np.maximum(data[name][key], -50), color=c, ls=ls, lw=2, marker='o', ms=5, mec='white', mew=1, label=label)
        ax.set_title(title, loc='left', fontsize=10.5, color=INK); ax.grid(color=GRID, lw=.8); ax.set_xlabel('Frequency (GHz)'); ax.set_axisbelow(True)
        ax.axvspan(5.7, 5.9, color='#f2f2f2', zorder=0)
        for s in ax.spines.values(): s.set_visible(False)
        ax.set_ylim(*((-4.0, -3.0) if key == 'S21' else (-52, -10)))
    axes[0].set_ylabel('dB'); fig.legend(*axes[0].get_legend_handles_labels(), loc='outside upper center', ncol=3, frameon=False)
    fig.savefig(OUT/'wilkinson_sparameters.png', dpi=170); plt.close(fig)


if __name__ == '__main__':
    data = {n: load(n) for n in {x[0] for x in SHOW+LINES}}
    outlines(data); curves(data)
    for p in [*sorted(HERE.glob('f_*.json')), *sorted(HERE.glob('r_*.json')), *sorted(HERE.glob('h_g*.json'))]:
        d = load(p.stem); i = int(np.argmin(abs(d['f']-5.8)))
        print(f"{p.stem:14s} {d['geo']['size'][0]:.2f}x{d['geo']['size'][1]:.2f} arm {d['geo']['arm_length']:.2f} tets {d['j']['tetrahedra']:7d} |", ' '.join(f"{k} {d[k][i]:6.2f}" for k in ('S11', 'S21', 'S31', 'S22', 'S32')),
              '| S11', np.round(d['S11'], 1), 'S32', np.round(d['S32'], 1))
