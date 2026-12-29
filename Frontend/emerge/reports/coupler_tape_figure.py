"""S41 before and after taping, as it would stand in the VNA files of board H. Run: python -m reports.coupler_tape_figure"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from .coupler_deembed import ROOT
from .coupler_tape import db, measured, simulated, through_vna

OUT = ROOT/'Notes/FunRad/Frontend/Coupler/assets/deembedding/couplers_2026_12_13/tape_prediction.png'
# colour, label, label offset
CASES = dict(combs=('#d55e00', 'both combs taped', (14, 0)), left=('#0072b2', 'one comb taped', (14, 0)))


def main():
    m = measured()['H']
    base, _ = simulated('none', 'comb')
    before = through_vna(m['core'], m)[0]*1e3
    fig, ax = plt.subplots(figsize=(7.2, 6))
    a = np.linspace(0, 2*np.pi, 361)
    ax.plot(abs(before)*np.cos(a), abs(before)*np.sin(a), color='#999999', lw=1, ls='--')
    ax.text(22, 41, f'every point on this circle\nreads {db(before/1e3):.0f} dB', color='#555555', fontsize=10)
    for case, (color, name, offset) in CASES.items():
        z = through_vna(m['core']+simulated(case, 'comb')[0]-base, m)[0]*1e3
        ax.annotate('', (z.real, z.imag), (before.real, before.imag), arrowprops=dict(arrowstyle='->', color=color, lw=2.5, shrinkA=5, shrinkB=4))
        ax.plot(z.real, z.imag, 'o', color=color, ms=8)
        ax.annotate(f'{name}\n{db(z/1e3):.0f} dB, change {abs(z-before):.0f}', (z.real, z.imag), xytext=offset, textcoords='offset points', va='center', fontsize=10)
    ax.plot(before.real, before.imag, 'ko', ms=8)
    ax.annotate(f'no tape\n{db(before/1e3):.0f} dB', (before.real, before.imag), xytext=(14, -2), textcoords='offset points', va='center', fontsize=10)
    ax.axhline(0, color='#cccccc', lw=.8, zorder=0)
    ax.axvline(0, color='#cccccc', lw=.8, zorder=0)
    ax.set(aspect='equal', xlim=(-60, 75), ylim=(-52, 58), xlabel='Real part of S41 (× 0.001)', ylabel='Imaginary part of S41 (× 0.001)',
           title='Predicted S41 in the VNA file, board H, 5.8 GHz')
    ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT, dpi=150, facecolor='white')
    print(OUT)


if __name__ == '__main__':
    main()
