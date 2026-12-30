"""Figures and numbers of the 1:4 divider in the note 'Wilkinson Divider Options'. python -m wilkinson.four_report"""
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from .designs import PAD_X, PAD_Y, PITCH
from .report import HERE, OUT, INK, SOFT, GRID
from .cascade import four, track
from .four_way import design

BLUE, ORANGE = '#257de0', '#f47230'
plt.rcdefaults()                                             # EMerge changes the matplotlib style
plt.rcParams.update({'font.family': 'Segoe UI', 'font.size': 10, 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'axes.edgecolor': GRID})


def load(name):
    d = np.load(HERE/f'{name}.npz'); f = np.asarray(d['f'], float); o = np.argsort(f); return f[o], d['Smat50'][o]


def nofeed(f, S):                                            # move the ports from the model's edge to the divider's own ends
    out = []
    for x, s in zip(f, S):
        c = np.array([1/track(x, m)[0, 1] for m in (2., *[2.+.3+1.2*np.sqrt(2)]*4)]); out.append(s*np.outer(c, c))
    return np.array(out)


def outline():
    g = design(); fig, ax = plt.subplots(figsize=(5.6, 7.6)); cu = '#d08a3c'
    for a, b, c, d in g['rects']: ax.add_patch(Rectangle((a, b), c-a, d-b, fc=cu, ec='none'))
    for q in g['polys']: ax.add_patch(Polygon(q, fc=cu, ec='none'))
    for i, (x, y) in enumerate(g['resistors']):
        for s in (-1, 1): ax.add_patch(Rectangle((x-PAD_X/2, y+s*PITCH/2-PAD_Y/2), PAD_X, PAD_Y, fc='#9a9a9a', ec='none'))
        ax.add_patch(Rectangle((x-.25, y-.5), .5, 1., fc='#2b2b2b', ec='none'))
        ax.text(1.6+(x-g['resistors'][0][0]), y, ('PD3', 'PD5', 'PD6')[i], ha='center', va='center', weight='bold')
    ax.text(-.25, 0, 'IN', ha='right', va='center', weight='bold')
    for n, y in (('LO1', 4.8), ('LO2', 3.8), ('LO3', -3.8), ('LO4', -4.8)): ax.text(g['xout']+.2, y, n, va='center', weight='bold')
    def dim(p, q, t, off, vertical=False):
        ax.annotate('', p, q, arrowprops=dict(arrowstyle='<->', color=SOFT, lw=1)); m = ((p[0]+q[0])/2, (p[1]+q[1])/2)
        ax.text(m[0]+off[0], m[1]+off[1], t, color=SOFT, ha='center', va='center', rotation=90 if vertical else 0)
    w, h = g['size']; dim((0, -h/2-.6), (w, -h/2-.6), f'{w:.1f} mm', (0, -.4)); dim((w+1.6, -h/2), (w+1.6, h/2), f'{h:.1f} mm', (.4, 0), True)
    dim((5.2, -g['y2']), (5.2, g['y2']), f"{2*g['y2']:.1f} mm", (.35, 0), True)
    ax.set_xlim(-1.2, w+2.4); ax.set_ylim(-h/2-1.4, h/2+.3); ax.set_aspect('equal'); ax.axis('off')
    fig.savefig(OUT/'wilkinson_1to4_outline.png', dpi=150, bbox_inches='tight'); plt.close(fig)


def curves(f, S):
    db = lambda v: 20*np.log10(abs(v)); fig, axes = plt.subplots(1, 3, figsize=(11, 3.9), layout='constrained')
    r = np.load(HERE/'r_bare.npz'); fc = np.asarray(r['f'], float); C = np.array([four(s, x, 4.81) for x, s in zip(fc, r['Smat50'])])
    show = [('Reflection', [('Input', BLUE, (0, 0)), ('Outputs', ORANGE, (1, 1))], (-52, -10)),
            ('Isolation between outputs', [('LO1 to LO2', BLUE, (2, 1)), ('LO1 to LO3', ORANGE, (3, 1))], (-60, -10)),
            ('Transmission to one output (ideal −6 dB)', [('LO1', BLUE, (1, 0)), ('LO2', ORANGE, (2, 0))], (-8, -6))]
    for ax, (t, L, y) in zip(axes, show):
        for n, c, (a, b) in L:
            ax.plot(f/1e9, db(S[:, a, b]), color=c, lw=2, marker='o', ms=5, mec='white', label=n)
            if y[1] == -10 or a == 1: ax.plot(fc/1e9, db(C[:, a, b]), color=c if y[1] == -10 else SOFT, lw=1.2, ls='--')
        ax.set_title(t, loc='left', fontsize=10.5, color=INK); ax.grid(color=GRID, lw=.8); ax.set_axisbelow(True); ax.set_xlabel('Frequency (GHz)'); ax.axvspan(5.7, 5.9, color='#f2f2f2', zorder=0)
        for s in ax.spines.values(): s.set_visible(False)
        ax.set_ylim(*y); ax.legend(frameon=False, loc='lower left', fontsize=9)
    axes[0].set_ylabel('dB'); fig.savefig(OUT/'wilkinson_1to4_sparameters.png', dpi=170); plt.close(fig)


def source(S, rl):                                           # isolation when the input sees a source with return loss rl, worst phase
    g = 10**(-rl/20)*np.exp(1j*np.linspace(0, 2*np.pi, 73)); q = lambda a, b: max(20*np.log10(abs(S[a, b]+S[a, 0]*x*S[0, b]/(1-x*S[0, 0]))) for x in g)
    return round(q(2, 1), 1), round(q(3, 1), 1)


if __name__ == '__main__':
    outline(); db = lambda v: np.round(20*np.log10(abs(v)), 2)
    for name in ('w4_sweep', 'w4_58'):
        f, S = load(name); S = nofeed(f, S)
        for x, s in zip(f, S): print(f'{name} {x/1e9:.2f} S11 {db(s[0,0])} Sn1 {db(s[1:,0])} Snn {db(np.diag(s)[1:])} S32 {db(s[2,1])} S42 {db(s[3,1])} S43 {db(s[3,2])} S52 {db(s[4,1])} phase {np.round(np.degrees(np.angle(s[1:,0]/s[1,0])),1)}')
        if name == 'w4_sweep': curves(f, S)
        i = int(np.argmin(abs(f-5.8e9))); print('isolation with source return loss', {rl: source(S[i], rl) for rl in (3, 9.6, 60)})
