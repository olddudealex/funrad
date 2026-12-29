"""Do over-etched comb fingers explain the measured coupler? No EM solve here.

Compares half_wave.comb_etched with the measured December core, and puts the measured
launches, load B and receiver around the simulated couplers to predict the VNA files.
Run from Frontend/emerge: python -m reports.coupler_etched. It writes numbers and one plot, never a note.
"""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from .coupler_core import DEST
from .coupler_deembed import ROOT
from .coupler_tape import db, describe, measured, through_vna

RESULTS = ROOT/'Frontend/emerge/half_wave/results'
MESHES = ('comb_coarse', 'comb', 'comb_fine')
CASES = {'drawn': 'comb_roughness/comb_rough4.5', 'sloped': 'comb_etched/sloped', 'straight': 'comb_etched/straight', 'straight65': 'comb_etched/straight65'}
F0 = 5.8
INPUTS = ((0, 2, 3), (1, 3, 2), (2, 0, 1), (3, 1, 0))       # driven, coupled, isolated


def simulated(case, mesh, f=F0):
    z = np.load(RESULTS/f'{CASES[case]}_{mesh}.npz')
    i = int(np.argmin(abs(z['f']-f*1e9)))
    assert abs(z['f'][i]-f*1e9) < 1e6
    return z['Smat50'][i]


def leakage(s):
    """Isolated over coupled signal for all four inputs."""
    return np.array([s[iso, i]/s[c, i] for i, c, iso in INPUTS])


def main():
    boards = measured()
    out = dict(meshes={}, measured={}, files={})
    for mesh in MESHES:
        base = simulated('drawn', mesh)
        out['meshes'][mesh] = {}
        for case in CASES:
            s = simulated(case, mesh)
            r = leakage(s)
            out['meshes'][mesh][case] = dict(**describe(s), leakage_all=[[v.real, v.imag] for v in r], S41_change=abs((s-base)[3, 0]),
                                             S11_dB=db(s[0, 0]))
            d = out['meshes'][mesh][case]
            print(mesh, case, 'C %.2f I %.2f D %.1f S21 %.3f' % (d['coupling_dB'], d['isolation_dB'], d['directivity_dB'], d['through_dB']),
                  'leakage', np.round(r[0], 3), 'S41 change %.4f' % d['S41_change'], 'S11 %.1f' % d['S11_dB'])
    for b, m in boards.items():
        r = leakage(m['core'])
        out['measured'][b] = dict(**describe(m['core']), leakage_all=[[v.real, v.imag] for v in r], directivity_all_dB=[-db(v) for v in r])
        print('measured', b, 'leakage', np.round(r, 3), 'D', np.round([-db(v) for v in r], 1), 'C %.2f' % describe(m['core'])['coupling_dB'])
        out['files'][b] = {c: through_vna(simulated(c, 'comb'), m)[1] for c in CASES}
        out['files'][b]['measured_core'] = through_vna(m['core'], m)[1]
        print('   D in the files, input P1:', {k: round(v, 1) for k, v in out['files'][b].items()})
    (DEST/'etched_combs.json').write_text(json.dumps(out, indent=1, default=float)+'\n', encoding='utf-8')
    figure(out)


def figure(out):
    fig, ax = plt.subplots(figsize=(8.2, 5.6))
    a = np.linspace(0, 2*np.pi, 721)
    for d in (15, 20, 25):
        r = 10**(-d/20)
        ax.plot(r*np.cos(a), r*np.sin(a), color='#cfcfcf', lw=1, zorder=0)
        t = 2.6 if d == 15 else 1.05
        ax.text(r*np.cos(t), r*np.sin(t), f'{d} dB', color='#666666', fontsize=9, ha='center', va='center', bbox=dict(fc='white', ec='none', pad=1), zorder=1)
    ax.axhline(0, color='#cfcfcf', lw=.8, zorder=0)
    ax.axvline(0, color='#cfcfcf', lw=.8, zorder=0)
    sim = {c: np.mean([complex(*v) for v in out['meshes']['comb_fine'][c]['leakage_all']]) for c in CASES}
    order = [sim[c] for c in CASES]
    ax.plot([z.real for z in order], [z.imag for z in order], color='#257de0', lw=1.6, zorder=2)
    names = {'drawn': 'fingers as drawn', 'sloped': 'sloping sides', 'straight': '75 µm', 'straight65': '65 µm'}
    shift = {'drawn': (10, -4), 'sloped': (0, -20), 'straight': (0, 12), 'straight65': (4, 12)}
    for c, z in sim.items():
        ax.plot(z.real, z.imag, 'o', color='#257de0', ms=9, zorder=3, label='Simulation' if c == 'drawn' else None)
        ax.annotate(names[c], (z.real, z.imag), xytext=shift[c], textcoords='offset points', fontsize=10, ha={'drawn': 'left', 'sloped': 'center', 'straight': 'center', 'straight65': 'center'}[c])
    for b, marker, name in (('H', 's', 'horizontal'), ('V', '^', 'vertical')):
        z = np.array([complex(*v) for v in out['measured'][b]['leakage_all']])
        ax.plot(z.real, z.imag, marker, color='#f47230', ms=8, zorder=3, label=f'Measured, {name} board, four inputs')
    ax.set(aspect='equal', xlim=(-.24, .12), ylim=(-.14, .11), xlabel='Real part of isolated / coupled signal', ylabel='Imaginary part',
           title='Leakage of the coupler alone at 5.8 GHz (0 = perfect)')
    ax.spines[['top', 'right']].set_visible(False)
    ax.legend(frameon=False, loc='upper left', bbox_to_anchor=(0, -.13), ncol=3, fontsize=9.5)
    fig.savefig(DEST/'etched_combs.png', dpi=150, facecolor='white', bbox_inches='tight')


if __name__ == '__main__':
    main()
