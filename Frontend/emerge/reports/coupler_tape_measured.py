"""Kapton tape measured on 2026-12-26 on the horizontal board, against the prediction. No EM solve.

Files: S41 (VNA port 1 on P1, port 2 on P4), twice per state. Only one comb was taped at a time.
The change of S41 is compared with coupler_tape. The model's change of the whole 4-port is then
scaled to the measured size and added to the measured December core.
Run from Frontend/emerge: python -m reports.coupler_tape_measured. It writes numbers and one plot, never a note.
"""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from .coupler_core import DEST, s21_correction
from .coupler_deembed import ROOT
from .coupler_new_session import SOURCE, load
from .coupler_tape import RESULTS, db, measured, simulated, through_vna

FILES = ROOT/'Notes/FunRad/Frontend/Coupon/measurements/coupler_coupon_revB_7628_horizontal_kapton'
STATES = {'no tape': 'no_tape', 'side 2 taped': 'with_tape_side2', 'tape removed': 'tape_side2_removed', 'side 1 taped': 'with_tape_side1'}
F0, BAND = 5.8, (5.725, 5.875)
# file in comb_tape, its reference without tape
MODELS = {'100 um fingers, slots filled': ('left', 'none'), '100 um fingers, slots empty': ('left_bridged', 'none'),
          '75 um fingers, slots filled': ('left_straight', 'none_straight'), '75 um fingers, slots empty': ('left_bridged_straight', 'none_straight'),
          '65 um fingers, slots filled': ('left_straight65', 'none_straight65'), '65 um fingers, slots empty': ('left_bridged_straight65', 'none_straight65')}


def s41():
    out = {}
    for state, name in STATES.items():
        pair = []
        for i in (1, 2):
            f, s = load(FILES/f'S41_{name}_{i}.s2p')
            f = np.asarray(f)
            pair.append(s[:, 1]*s21_correction(f, 23.5))
        out[state] = np.array(pair)
    return f, out


def mirror(s):
    return s[np.ix_([1, 0, 3, 2], [1, 0, 3, 2])]


def polar(z):
    return dict(size=float(abs(z)), angle_deg=float(np.degrees(np.angle(z))))


def main():
    f, z = s41()
    band = (f >= BAND[0]) & (f <= BAND[1])
    k = int(np.argmin(abs(f-F0)))
    mean = {s: v.mean(0) for s, v in z.items()}
    before = (mean['no tape']+mean['tape removed'])/2
    out = dict(S41={s: dict(real=v[k].real, imag=v[k].imag, dB=db(v[k]), band_dB=db(v[band].mean())) for s, v in mean.items()},
               repeat_rms={s: float(np.sqrt(np.mean(abs(v[0]-v[1])**2))) for s, v in z.items()})
    g, d = load(SOURCE/'H_05_IN1_RX4_A2_B3.s2p')
    december = (d[:, 1]*s21_correction(np.asarray(g), 23.5))[int(np.argmin(abs(np.asarray(g)-F0)))]
    out['december_minus_now'] = float(abs(december-mean['no tape'][k]))
    out['removed_minus_no_tape'] = float(abs((mean['tape removed']-mean['no tape'])[band].mean()))
    change = {s: mean[s]-before for s in ('side 1 taped', 'side 2 taped')}
    out['change'] = {s: dict(**polar(c[band].mean()), band_size=[float(abs(c).min()), float(abs(c).max())]) for s, c in change.items()}
    m = measured()['H']
    start, d0, _ = through_vna(m['core'], m)
    out['model'] = {}
    for name, (case, ref) in MODELS.items():
        if not (RESULTS/f'{case}_comb.json').exists():
            continue
        (s, a), (r, b) = simulated(case, 'comb'), simulated(ref, 'comb')
        assert a['mesh_sha256'] == b['mesh_sha256'], 'different meshes'
        z1 = [through_vna(m['core']+q, m)[0]-start for q in (s-r, mirror(s-r))]
        out['model'][name] = dict(**polar(np.mean(z1)), either_comb=[float(abs(v)) for v in z1])
    base, _ = simulated('none', 'comb')
    dS = simulated('left', 'comb')[0]-base
    ratio = lambda c: -db(c[3, 0]/c[2, 0])
    out['core'] = {'no tape': dict(D_dB=ratio(m['core']), file_D_dB=d0)}
    for s, c in change.items():
        rows = []
        for q in (dS, mirror(dS)):              # which comb is side 1 is not known: do both
            scale = (c[band].mean()/(through_vna(m['core']+q, m)[0]-start)).real
            core = m['core']+scale*q
            rows.append((ratio(core), through_vna(core, m)[1], scale))
        rows = np.array(rows)
        out['core'][s] = dict(D_dB=rows[:, 0].tolist(), file_D_dB=rows[:, 1].tolist(), scale=rows[:, 2].tolist())
    (DEST/'tape_measured.json').write_text(json.dumps(out, indent=1, default=float)+'\n', encoding='utf-8')
    print(json.dumps(out, indent=1, default=float))
    figure(f, mean, before, change, out, m, start)


def figure(f, mean, before, change, out, m, start):
    colors = {'side 1 taped': '#257de0', 'side 2 taped': '#f47230'}
    band = (f >= BAND[0]) & (f <= BAND[1])
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.5, 5.2), gridspec_kw=dict(width_ratios=(1, 1.15)))
    b = before[band].mean()*1e3
    ax.plot(b.real, b.imag, 'ko', ms=8, zorder=4)
    ax.annotate(f'no tape\n{db(b/1e3):.1f} dB', (b.real, b.imag), xytext=(12, 4), textcoords='offset points', fontsize=10)
    for s, c in change.items():
        e = b+c[band].mean()*1e3
        ax.annotate('', (e.real, e.imag), (b.real, b.imag), arrowprops=dict(arrowstyle='->', color=colors[s], lw=2.5, shrinkA=5, shrinkB=0), zorder=3)
        ax.annotate(f'{s}\n{db(e/1e3):.1f} dB', (e.real, e.imag), xytext=(16, -6) if s.endswith('1 taped') else (16, -14), textcoords='offset points', fontsize=10)
    p = b+out['model']['100 um fingers, slots filled']['size']*1e3*np.exp(1j*np.radians(out['model']['100 um fingers, slots filled']['angle_deg']))
    ax.annotate('', (p.real, p.imag), (b.real, b.imag), arrowprops=dict(arrowstyle='->', color='#888888', lw=1.6, ls='--', shrinkA=5, shrinkB=0), zorder=2)
    ax.annotate('prediction made\nbefore the test', (p.real, p.imag), xytext=(-12, 8), textcoords='offset points', ha='right', fontsize=10, color='#555555')
    ax.plot(0, 0, '+', color='black', ms=11)
    ax.annotate('0 = no leakage', (0, 0), xytext=(-6, 8), textcoords='offset points', ha='right', fontsize=9.5)
    ax.set(aspect='equal', xlim=(-50, 4), ylim=(-6, 42), xlabel='Real part of S41 (× 0.001)', ylabel='Imaginary part of S41 (× 0.001)')
    ax.set_title('Measured S41, average of 5.725–5.875 GHz', loc='left', fontsize=11)
    for s, c in change.items():
        bx.plot(f, abs(c)*1e3, color=colors[s], lw=1.8)
        bx.text(6.31, abs(c[-60:]).mean()*1e3, s, color='#333333', fontsize=10, va='center')
    r = abs(mean['tape removed']-mean['no tape'])*1e3
    bx.plot(f, r, color='#888888', lw=1.2)
    bx.text(6.31, r[-60:].mean(), 'tape removed', color='#333333', fontsize=10, va='center')
    bx.axvspan(*BAND, color='#eeeeee', zorder=0)
    bx.set(xlim=(5.3, 6.3), ylim=(0, None), xlabel='Frequency, GHz', ylabel='Change of S41 (× 0.001)')
    bx.set_title('Size of the change against no tape', loc='left', fontsize=11)
    bx.grid(axis='y', color='#e5e5e5', lw=.8)
    for q in (ax, bx):
        q.spines[['top', 'right']].set_visible(False)
    fig.tight_layout()
    fig.savefig(DEST/'tape_measured.png', dpi=140, facecolor='white', bbox_inches='tight')


if __name__ == '__main__':
    main()
