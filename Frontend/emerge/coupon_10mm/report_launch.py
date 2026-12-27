"""Figures and numbers for Coupon report 13: one launch, measured versus EMerge.

Run from Frontend/emerge, after reports.coupler_core:
python -m coupon_10mm.report_launch. No EM solve; it does not write the note.
"""
import hashlib
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .launch_extraction import C0, REAL_STEM, STEM, coupon, missing_power, simulated
from .report_line_parameters import smith_grid
from .report_paths import HERE, REPORTS
from reports.coupler_core import DEST, S21_DELAY_PS, SUBSETS, db, line_files, s21_correction
from reports.coupler_core_figures import BOARD, EMERGE, NOTE, style

OUT = REPORTS/'assets/launch'
MEASURED = BOARD['H']


def at_f(f, fs, z):
    return np.interp(f, fs, z.real)+1j*np.interp(f, fs, z.imag)


def plane_candidates(f, measured, fs, simulated_phase):
    """Positions (ps outside the EMerge port, negative = towards the board) that explain the phase.

    A shift d rotates S11, and S21^2 of one launch, by exp(-2jwd), so the answer
    repeats every 86 ps at 5.8 GHz. Agreement is 1 when the phase fits at every
    frequency; the slope over the band decides between the repeats.
    """
    r = measured/at_f(f, fs, simulated_phase)
    r = r/abs(r)
    delays = np.arange(-150, 150, .1)
    score = np.array([np.mean(r*np.exp(4j*np.pi*f*d*1e-3)).real for d in delays])
    peaks = [k for k in range(1, len(delays)-1) if score[k] > score[k-1] and score[k] >= score[k+1] and score[k] > .5]
    return [dict(ps=round(float(delays[k]), 1), agreement=float(score[k])) for k in peaks]


def one_port_calibration(true, opened, shorted, load):
    """S11 a VNA shows when it assumes 1, -1 and 0 for the open, short and load, but they are really these."""
    k = (shorted-load)/(opened-load)
    c = -(1+k)/(shorted+k*opened)
    return (1+c*opened)/(opened-load)*(true-load)/(1+c*true)


def load_effect(f, s11):
    """Apparent plane shift (ps) and phase error of S11 caused by a reflecting LOAD standard alone.

    Every length of the load up to 400 ps and four phases are tried; open and short are perfect.
    A second result: open and short 54 ps long, load perfect.
    """
    trial = np.arange(-60, 40.01, .25)                    # longer shifts only repeat the same phase
    turn = np.exp(4j*np.pi*np.outer(trial, f)*1e-3)
    def shift(shown):
        r = shown/s11
        return trial[np.argmax((turn@(r/abs(r)).T).real, axis=0)]
    length = np.arange(0, 400, 2.)[:, None]
    away = np.exp(-4j*np.pi*length*f*1e-3)
    rows = {}
    for size in (-40, -30, -20):
        shown = np.vstack([one_port_calibration(s11, 1, -1, 10**(size/20)*q*away) for q in (1, 1j, -1, -1j)])
        rows[f'load {size} dB'] = dict(largest_shift_ps=float(abs(shift(shown)).max()),
                                       largest_phase_error_deg=float(abs(np.degrees(np.angle(shown/s11))).max()))
    end = np.exp(-4j*np.pi*54*f*1e-3)
    rows['open and short 54 ps long'] = dict(shift_ps=float(shift(one_port_calibration(s11, end, -end, 0)[None])[0]))
    return rows


def slope_figure(f, reflection, lines, inside, outside):
    """Measured minus EMerge phase, each from its own plane: its slope tells which plane position is right."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.9), sharey=True, constrained_layout=True)
    guess = lambda ps: (lambda y: y-360*np.round((np.interp(5.8, f, y)-195)/360))(-720*f*ps*1e-3)
    bring = lambda r: (lambda y: y-360*np.round((np.interp(5.8, f, y)-195)/360))(np.degrees(np.unwrap(np.angle(r))))
    for ax in axes:
        ax.plot(f, guess(inside), color=EMERGE, lw=5, alpha=.4, label=f'expected if the plane is {-inside:.1f} ps inside')
        ax.plot(f, guess(outside), color=NOTE, lw=2, ls=(0, (4, 2)), label=f'expected if the plane is {outside:.1f} ps outside')
        style(ax, 'Measured − EMerge (degrees)', (150, 240))
    axes[0].plot(f, bring(reflection), color=MEASURED, lw=2, label='measured S11 of one launch')
    axes[0].set_title('S11 of the launch: rises, but not smoothly')
    colours = {10: MEASURED, 40: '#d55e00', 90: '#aa4499'}
    for (length, direction), r in lines.items():
        axes[1].plot(f, bring(r), color=colours[length], lw=1.6, ls='-' if direction == 'direct' else ':',
                     label=f'{length} mm line, {direction}')
    axes[1].set_title('S21 of the six line files: all follow the "inside" slope')
    axes[1].set_ylabel('')
    axes[0].legend(loc='upper left')
    axes[1].legend(*[x[2:] for x in axes[1].get_legend_handles_labels()], loc='upper left', ncol=2)
    fig.savefig(OUT/'plane_slopes.png', dpi=150, facecolor='white')
    plt.close(fig)


def phase_figure(f, fs, before, after):
    """before/after: {key: (measured, EMerge)}. Returns the phase differences shown in the panels."""
    fig, axes = plt.subplots(2, 3, figsize=(12.5, 7.4), sharex=True, sharey=True, constrained_layout=True)
    names = dict(S11='S11, from the cable', S22='S22 (e11), from the track', S21='S21, one pass')
    out = {}
    for row, word, pair in zip(axes, ('before', 'after'), (before, after)):
        out[word] = {}
        for ax, (key, (measured, model)) in zip(row, pair.items()):
            style(ax, '', (-180, 180))
            ax.set_yticks(range(-180, 181, 60))
            wrap = lambda z: np.degrees(np.angle(z))
            ax.plot(f, wrap(measured), color=MEASURED, lw=2, label='measured')
            ax.plot(fs, wrap(model), 'o-', color=EMERGE, lw=2, ms=5, label='EMerge')
            d = np.degrees(np.angle(measured/at_f(f, fs, model)))
            out[word][key] = dict(at_5p8_deg=float(np.interp(5.8, f, d)), median_deg=float(np.median(d)), largest_deg=float(abs(d).max()))
            ax.set_title(f'{word.capitalize()}: {names[key]}')
            ax.text(.03, .05, f'typical difference {np.median(abs(d)):.0f}°, largest {abs(d).max():.0f}°', transform=ax.transAxes)
            ax.set_xlabel('Frequency (GHz)' if word == 'after' else '')
        row[0].set_ylabel('Phase (degrees)')
    axes[0, 1].legend(loc='upper right')
    fig.savefig(OUT/'phase_before_after.png', dpi=150, facecolor='white')
    plt.close(fig)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    m = np.load(DEST/'core_extraction.npz')
    sim = simulated()
    f, fs = m['f'], sim['f']/1e9
    deg = lambda z: np.degrees(np.unwrap(np.angle(z)))
    planes = {key: plane_candidates(f, m['all_'+key]**n, fs, sim[key]**n) for key, n in (('S11', 1), ('S21', 2))}
    delay = max(planes['S11'], key=lambda c: c['agreement'])['ps']
    raw = line_files()
    index = np.load(DEST/'line_fixture_diagnostic.npz')['indices']
    ratios, slopes = {}, {}                                            # raw S21 files, no launch fit: which repeat is right
    for (length, direction), y in raw.items():
        v = coupon(*(at_f(f, fs, sim[key]) for key in ('S11', 'S22')), at_f(f, fs, sim['S21'])**2, m['all_gamma'], (length+4.8)/1000)[1]
        r = y[index, 1]*s21_correction(f, S21_DELAY_PS)/v
        ratios[length, direction] = r
        slopes[f'{length} mm {direction}'] = -np.polyfit(f, np.unwrap(np.angle(r)), 1)[0]/(4*np.pi)*1e3
    # EMerge moved from its own port to the evaluated VNA plane (S21: same plane at both ends)
    moved = dict(S11=sim['S11']*np.exp(-4j*np.pi*fs*delay*1e-3), S22=sim['S22'], S21=sim['S21']*np.exp(-2j*np.pi*fs*delay*1e-3))
    sign = np.sign((np.interp(5.8, f, (m['all_S21']/abs(m['all_S21'])).real)*moved['S21'][np.argmin(abs(fs-5.8))].real
                    + np.interp(5.8, f, (m['all_S21']/abs(m['all_S21'])).imag)*moved['S21'][np.argmin(abs(fs-5.8))].imag))
    moved['S21'] = moved['S21']*sign                       # S21 = sqrt(t): its overall sign is arbitrary
    outside = min((c['ps'] for c in planes['S11'] if c['ps'] > 0))
    slope_figure(f, m['all_S11']/at_f(f, fs, sim['S11']), ratios, delay, outside)
    raw_s21 = m['all_S21']*np.exp(-2j*np.pi*f*S21_DELAY_PS*.5e-3)     # one launch carries half of the extra delay
    left = m['all_S11']-at_f(f, fs, moved['S11'])            # reflection a calibration load would need to explain S11
    s11_gap = dict(at_5p8_dB=float(np.interp(5.8, f, db(left))), range_dB=[float(db(left).min()), float(db(left).max())],
                   phase_deg_5p3_5p8_6p3=np.interp([5.3, 5.8, 6.3], f, np.degrees(np.unwrap(np.angle(left)))).tolist())
    phases = phase_figure(f, fs, dict(S11=(m['all_S11'], sim['S11']), S22=(m['uncorrected_S22'], sim['S22']), S21=(raw_s21, sim['S21'])),
                          {key: (m['all_'+key], moved[key]) for key in ('S11', 'S22', 'S21')})

    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), constrained_layout=True)
    panels = [('S11', 'S11: reflection seen from the cable', (-30, -5)), ('S22', 'S22 (e11): reflection seen from the track', (-30, -5)),
              ('S21', 'S21: one pass through the launch', (-2, 1))]
    for ax, (key, title, limits) in zip(axes, panels):
        y = np.array([db(m[f'{n}_{key}']) for n in SUBSETS])
        ax.fill_between(f, y.min(0), y.max(0), color=MEASURED, alpha=.2, lw=0, label='measured, all choices of line lengths')
        ax.plot(f, y[0], color=MEASURED, lw=2, label='measured, 10+40+90 mm lines')
        ax.plot(fs, db(sim[key]), 'o-', color=EMERGE, lw=2, ms=6, label='EMerge, εr 4.8')
        style(ax, 'dB', limits)
        ax.set_title(title)
    axes[2].axhline(0, color=NOTE, lw=1)
    axes[0].legend(loc='lower left')
    fig.savefig(OUT/'launch_comparison.png', dpi=150, facecolor='white')
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 6.6), constrained_layout=True)
    smith_grid(ax, zoom=True)
    ax.set(xlim=(-.35, .35), ylim=(-.35, .35))
    for name in list(SUBSETS)[1:]:
        z = m[f'{name}_S22']
        ax.plot(z.real, z.imag, color=MEASURED, lw=1, alpha=.35, label='measured, two-line choices' if name == '10_90' else None)
    for z, freq, colour, label in ((m['all_S22'], f, MEASURED, 'measured, 10+40+90 mm lines'),
                                   (sim['S22'], fs, EMERGE, 'EMerge, εr 4.8')):
        ax.plot(z.real, z.imag, 'o-' if len(z) < 20 else '-', ms=4, color=colour, lw=2, label=label)
        k = np.argmin(abs(freq-5.8))
        ax.plot(z[k].real, z[k].imag, '*', ms=17, color=colour, mec='white', mew=1, zorder=10)
        ax.annotate('5.3 GHz', (z[0].real, z[0].imag), textcoords='offset points', xytext=(-4, -22), fontsize=9, color=NOTE)
    z = m['uncorrected_S22']
    k = np.argmin(abs(f-5.8))
    ax.plot(z.real, z.imag, color=NOTE, lw=1.6, ls=(0, (4, 2)), label='measured, before the S21 correction')
    ax.plot(z[k].real, z[k].imag, '*', ms=15, color=NOTE, mec='white', mew=1, zorder=9)
    ax.set(xlabel='Re', ylabel='Im')
    ax.set_title('S22 (e11) on a Smith chart; stars: 5.8 GHz', fontsize=11)
    ax.legend(loc='lower left', fontsize=9, frameon=True)
    fig.savefig(OUT/'launch_smith.png', dpi=160, facecolor='white')
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.6), constrained_layout=True)
    curves = [('', REAL_STEM, '10 mm track, no added vias', NOTE, '-'), ('_plus7mm', REAL_STEM, '17 mm track, no added vias', '#d55e00', '-'),
              ('_stitched', STEM, '10 mm track, ground vias added', NOTE, '--'),
              ('_plus7mm_stitched', STEM, '17 mm track, ground vias added', EMERGE, '-')]
    lost = {}
    for extra, stem, label, colour, ls in curves:
        hz, y = missing_power(extra, stem)
        lost[label] = (100*y).tolist()
        ax.plot(hz/1e9, 100*y, 'o', ls=ls, color=colour, lw=2, ms=5, label=label)
    style(ax, 'Power that does not come out (%)', (0, 25))
    ax.set_title('EMerge: the longer board loses extra power unless ground vias are added')
    ax.legend(loc='lower right')
    fig.savefig(OUT/'plane_resonance.png', dpi=160, facecolor='white')
    plt.close(fig)

    rows = {}
    for ghz in (5.725, 5.8, 5.875):
        k = np.argmin(abs(f-ghz))
        at = lambda key: complex(np.interp(ghz, fs, sim[key].real), np.interp(ghz, fs, sim[key].imag))
        rows[ghz] = {key: dict(measured_dB=db(m[f'all_{key}'][k]), measured_deg=np.degrees(np.angle(m[f'all_{key}'][k])),
                               measured_range_dB=[min(db(m[f'{n}_{key}'][k]) for n in SUBSETS), max(db(m[f'{n}_{key}'][k]) for n in SUBSETS)],
                               emerge_dB=db(at(key)), emerge_deg=np.degrees(np.angle(at(key)))) for key in ('S11', 'S22', 'S21')}
    k, j = np.argmin(abs(f-5.8)), np.argmin(abs(fs-5.8))
    eps = lambda g, hz: (g.imag*C0/(2*np.pi*hz))**2
    loss = lambda g: g.real*20*np.log10(np.e)/100
    summary = dict(values=rows, planes=dict(s11_beyond_emerge_port_ps=delay, s21_extra_ps=S21_DELAY_PS, candidates=planes, raw_S21_slope_ps=slopes,
                                             phase_difference=phases, s11_gap=s11_gap, load_standard=load_effect(fs, sim['S11'])),
                   uncorrected_S22_5p8_deg=np.degrees(np.angle(m['uncorrected_S22'][np.argmin(abs(f-5.8))])), track=dict(
        measured=dict(eps_eff=eps(m['all_gamma'][k], 5.8e9), loss_dB_per_cm=loss(m['all_gamma'][k])),
        emerge=dict(eps_eff=eps(sim['gamma'][j], 5.8e9), loss_dB_per_cm=loss(sim['gamma'][j]))),
        emerge_holdout_max_error=sim['holdout_error'].max(axis=0).tolist(),
        missing_power_percent=lost,
        emerge_S_dB={key: db(sim[key]).tolist() for key in ('S11', 'S22', 'S21')},
        emerge_S22_deg=np.degrees(np.angle(sim['S22'])).tolist(), emerge_f_GHz=fs.tolist(),
        source_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                       [HERE/f'{STEM}{x}_stitched.npz' for x in ('', '_plus7mm', '_plus3p5mm')]+
                       [HERE/f'{REAL_STEM}{x}.npz' for x in ('', '_plus7mm')]+[DEST/'core_extraction.npz', Path(__file__)]})
    (OUT/'metrics.json').write_text(json.dumps(summary, indent=2, default=float)+'\n')
    print(json.dumps({k: v for k, v in summary.items() if k != 'source_sha256'}, default=lambda x: round(float(x), 3)))


if __name__ == '__main__':
    main()
