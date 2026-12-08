"""Append vertical-line evidence without mixing VNA-loaded S11 into load checks."""
import numpy as np
import matplotlib.pyplot as plt

from .report_revb_measurements import load, db


def compare_vertical_line(measurements, out, model2d, derive):
    vertical = measurements/'coupon_revB_7628_vertical_90mm_5.3_6.3GHz_nanoVNA.s2p'
    horizontal = measurements/'coupon_revB_7628_horizontal_90mm_5.3_6.3GHz_nanoVNA.s2p'
    reference = measurements/'coupon_revB_7628_horizontal_10mm_5.3_6.3GHz_nanoVNA.s2p'
    v, h, short = load(vertical), load(horizontal), load(reference)
    f = short[0]
    assert np.array_equal(v[0], f) and np.array_equal(h[0], f)
    assert len(f) == 1001 and np.allclose(f[[0, -1]], [5.3, 6.3])
    assert v[1].shape == (1001, 4) and np.all(v[1][:, 2:] == 0)
    extracted, branches = {}, {}
    for label, data in [('Horizontal', h), ('Vertical', v)]:
        phase = np.angle(data[1][0, 1]/short[1][0, 1])
        expected = -2*np.pi*f[0]*1e9*.08*np.sqrt(model2d['eps_eff'])/299792458.
        turns = int(np.rint((phase-expected)/(2*np.pi)))
        extracted[label] = derive(data, short, .08, turns)
        branches[label] = dict(turns=turns, wrapped_ratio_phase_deg=float(np.rad2deg(phase)),
                               corrected_ratio_phase_deg=float(np.rad2deg(phase-2*np.pi*turns)),
                               expected_ratio_phase_deg=float(np.rad2deg(expected)))
    colors = {'Horizontal': '#0072b2', 'Vertical': '#d55e00'}
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), constrained_layout=True)
    for label, data in [('Horizontal', h), ('Vertical', v)]:
        color, e = colors[label], extracted[label]
        axes[0, 0].plot(f, db(data[1][:, 1]), color=color, lw=1,
                        label=f'{label} 90 mm'+(' (Dec 6)' if label == 'Vertical' else ' (Nov 4)'))
        axes[1, 0].plot(f, e['eps'], color=color, lw=1,
                        label=f'{label} 90 / horizontal 10 mm'+(' *' if label == 'Vertical' else ''))
        axes[1, 1].plot(f, e['attenuation']*10, color=color, lw=1, label=f'{label} 90 / H10 mm')
    axes[0, 1].plot(f, db(v[1][:, 1]/h[1][:, 1]), color='#009e73', lw=1,
                    label='Vertical minus horizontal 90 mm')
    axes[0, 1].axhline(0, color='#777777', ls=':', lw=1)
    axes[1, 0].axhline(model2d['eps_eff'], color='#333333', ls='--', lw=1.3,
                      label=f'2-D prediction: {model2d["eps_eff"]:.3f}')
    for ax, title, ylabel in zip(axes.flat,
                                ['Same nominal length: raw transmission', 'Transmission difference',
                                 'Provisional phase-derived εeff', 'Apparent line attenuation'],
                                ['S21 (dB)', 'ΔS21 (dB)', 'Effective permittivity', 'Loss (dB/cm)']):
        ax.set(title=title, xlabel='Frequency (GHz)', ylabel=ylabel, xlim=(5.3, 6.3))
        ax.grid(alpha=.25)
        ax.legend(fontsize=8)
    fig.suptitle('Revision B: horizontal versus vertical 90 mm line\n'
                 '* Vertical/reference measurements are from different sessions; no independent vertical 10 mm reference')
    fig.savefig(out/'vertical_orientation.png', dpi=170)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), constrained_layout=True)
    for label, e in extracted.items():
        color = colors[label]
        axes[0].plot(f, np.rad2deg(e['phase']), color=color, lw=1, label=f'{label}: measured phase ratio')
        axes[0].plot(f, np.rad2deg(e['fit']), color=color, ls='--', lw=1.8,
                     label=f'{label}: straight-line fit, {e["delay_ps"]:.1f} ps')
        axes[1].plot(f, np.rad2deg(e['phase']-e['fit']), color=color, lw=1,
                     label=f'{label}: RMS {e["phase_fit_rms_deg"]:.2f}°')
    for ax, ylabel in zip(axes, ['Differential phase (deg)', 'Measured minus fitted phase (deg)']):
        ax.set(xlabel='Frequency (GHz)', ylabel=ylabel, xlim=(5.3, 6.3))
        ax.grid(alpha=.25)
        ax.legend(fontsize=8)
    fig.suptitle('90 mm / horizontal 10 mm reference: phase and fitted delay\n'
                 'Each fit uses all 1,001 points; vertical is a cross-session diagnostic')
    fig.savefig(out/'vertical_phase_fits.png', dpi=170)
    plt.close(fig)
    centre = int(np.argmin(abs(f-5.8)))
    summary = dict(reference=reference.name, horizontal=horizontal.name, vertical=vertical.name,
                   limitation='Cross-session ratio to horizontal 10 mm; no vertical external-load S1P supplied',
                   phase_branch=branches, cases={})
    for label, data in [('Horizontal', h), ('Vertical', v)]:
        e, s21 = extracted[label], db(data[1][:, 1])
        summary['cases'][label] = dict(S21_5p8GHz_dB=float(s21[centre]),
            median_S21_dB=float(np.median(s21)), median_eps_eff=float(np.median(e['eps'])),
            min_eps_eff=float(e['eps'].min()), max_eps_eff=float(e['eps'].max()),
            median_attenuation_dB_per_cm=float(np.median(e['attenuation'])*10),
            differential_delay_ps=e['delay_ps'], phase_fit_rms_deg=e['phase_fit_rms_deg'])
    delta = db(v[1][:, 1]/h[1][:, 1])
    summary['median_vertical_minus_horizontal_S21_dB'] = float(np.median(delta))
    summary['relative_median_eps_change_percent'] = float((np.median(extracted['Vertical']['eps'])/
                                                         np.median(extracted['Horizontal']['eps'])-1)*100)
    return vertical_line_text(summary, vertical), summary, [vertical]


def vertical_line_text(summary, vertical):
    """Format the report section separately so prose edits need not redraw plots."""
    vh, vv = summary['cases']['Horizontal'], summary['cases']['Vertical']
    return rf'''## Vertical 90 mm line — added December 6

![Horizontal and vertical 90 mm transmission, effective permittivity and loss](assets/line_parameters/vertical_orientation.png)

**The horizontal and vertical lines behave very similarly.** Their S21 curves have almost the same shape, with the vertical line showing about **0.5 dB less loss** across the band (median difference: **{summary['median_vertical_minus_horizontal_S21_dB']:+.2f} dB**).

This small offset could come from connector soldering, calibration or reconnection differences. The measurements were also made about a month apart: November 4 for the horizontal line and December 6 for the vertical line.

Using the existing **horizontal 10 mm reference**, the estimated εeff is **{vv['median_eps_eff']:.3f} vertically** and **{vh['median_eps_eff']:.3f} horizontally**, a difference of only **{abs(summary['relative_median_eps_change_percent']):.1f}%**. The corresponding attenuation estimates are **{vv['median_attenuation_dB_per_cm']:.2f} and {vh['median_attenuation_dB_per_cm']:.2f} dB/cm**.

![Phase ratios, straight-line fits and residuals for both orientations](assets/line_parameters/vertical_phase_fits.png)

The phase curves and fitted delays are close too: **{vv['differential_delay_ps']:.1f} ps vertically** and **{vh['differential_delay_ps']:.1f} ps horizontally** for the extra 80 mm. The vertical data add transmission and phase; the impedance comparison above remains unchanged.

[Vertical 90 mm raw measurement](measurements/{vertical.name}).

'''
