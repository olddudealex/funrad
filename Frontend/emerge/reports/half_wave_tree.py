"""Decision tree of the plain half-wave search, drawn from the saved runs. No EM solve.

Run from Frontend/emerge: python -m reports.half_wave_tree
"""
import json
import textwrap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .half_wave_report import DEST, RESULTS
from .half_wave_search import row

# run, column, row, decision taken after looking at it
NODES = [('dec_rough', 0, 0, 'coupling 2.4 dB too weak: smaller gap'),
         ('g45_L135', 1, 0, 'nearly there: a bit less gap, a bit longer'),
         ('g43_L133', 2, 1, 'too short: peak too high. Rejected'),
         ('g43_L136', 2, 0, 'chosen'),
         ('g43_etch25', 3, -1.5, ''), ('g43_etch35', 3, -.5, ''), ('g43_er43', 3, .5, ''), ('g43_er47', 3, 1.5, ''), ('g43_fine', 3, 2.5, '')]
LINKS = [('dec_rough', 'g45_L135'), ('g45_L135', 'g43_L136'), ('g45_L135', 'g43_L133')]
CHECKS = {'g43_etch25': 'Tracks 25 µm narrower', 'g43_etch35': 'Tracks 35 µm narrower', 'g43_er43': 'Dk 4.3', 'g43_er47': 'Dk 4.7', 'g43_fine': 'Finer mesh'}


def main():
    fig, ax = plt.subplots(figsize=(14, 6.4))
    at = {}
    for name, x, y, note in NODES:
        m = json.loads((RESULTS/f'plain/{name}.json').read_text(encoding='utf-8'))['drawn_mm']
        r = row([f'plain/{name}'])
        head = CHECKS.get(name) or f"Gap {m['gap']:.2f} mm, length {m['length']:.1f} mm"
        text = f"{head}\ncoupling {r['coupling_dB']:.1f} dB, peak {r['peak_GHz']:.2f} GHz\nD in the band {r['D_band_dB'][0]:.0f}–{r['D_band_dB'][1]:.0f} dB".replace('-', '−')
        color = '#d5eee1' if name == 'g43_L136' else '#ffe0db' if name == 'g43_L133' else '#f3f3f3' if name in CHECKS else '#e7f0f7'
        px, py = x*4.1, -y*1.25
        at[name] = (px, py)
        ax.text(px, py, text, ha='center', va='center', fontsize=9.5, bbox=dict(boxstyle='round,pad=.45', fc=color, ec='#849ba7'), zorder=3)
        if note:
            ax.text(px, py-.52, '\n'.join(textwrap.wrap(note, 34)), ha='center', va='top', fontsize=9.5, color='#444444', style='italic')
    links = LINKS+[('g43_L136', n) for n in CHECKS]
    for a, b in links:
        (x, y), (u, v) = at[a], at[b]
        ax.annotate('', (u-1.66, v), (x+1.66, y), arrowprops=dict(arrowstyle='-|>', color='#57788b', lw=1.3, ls='--' if b in CHECKS else '-', shrinkA=0, shrinkB=0), zorder=1)
    ax.text(3*4.1, 1.5*1.25+.65, 'Checks of the chosen design', ha='center', fontsize=10.5)
    ax.set(xlim=(-1.8, 14.1), ylim=(-3.8, 2.9))
    ax.axis('off')
    fig.savefig(DEST/'decision_tree.png', dpi=140, facecolor='white', bbox_inches='tight')


if __name__ == '__main__':
    main()
