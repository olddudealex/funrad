"""Compare revision-B couplers with saved FEM and line coupons.

Run from Frontend/emerge: python -m reports.coupler_measurements
No EM solve. External-line and frequency-scaling curves are diagnostics only.
"""
from pathlib import Path
import hashlib
import json
import re

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from coupon_10mm.report_revb_measurements import load, db
from coupon_10mm.report_line_parameters import derive
from reports.coupler_prediction import HERE, wide_run
from reports.coupler_loads import analyse as analyse_loads
from reports.coupler_vertical import compare_vertical_coupler
from reports.coupler_solver_comparison import add_matched

ROOT = HERE.parents[1]
VAULT = ROOT/'Notes/FunRad'
REPORT = VAULT/'Frontend/Coupler/Archive/Coupler Measurement Comparison.md'
MEAS = VAULT/'Frontend/Coupon/measurements'
SOURCE = MEAS/'coupler_coupon_revB_7628_horizontal'
OUT = VAULT/'Frontend/Coupler/assets/measurements'
BOARD = ROOT/'Frontend/kicad/FrontendPCBCoupon/FrontendPCBCoupon.kicad_pcb'
FILES = {
    'S11': 'S11_(loads_2a_3b_4c).s1p',
    'S21': 'S21_(loads_3b_4c).s2p',
    'S31': 'S31_(loads_2a_4c).s2p',
    'ab': 'S41_(loads_2a_3b).s2p',
    'cb': 'S41_(loads_2c_3b).s2p',
    'ac': 'S41_(loads_2a_3c-tightened-fully).s2p',
    'ac_loose': 'S41_(loads_2a_3c-not-tightened-fully).s2p',
    'ab2': 'S41_(loads_2a_3b)_2.s2p',
    'ac2': 'S41_(loads_2a_3c-tightened-fully)_2.s2p',
    'ac3': 'S41_(loads_2a_3c-tightened-fully)_3.s2p',
    'S31repeat': 'S31_(loads_2a_4c)_2.s2p',
    'S31ab': 'S31_(loads_2a_4b).s2p',
}
REPEATS = {'ab2': 'ab', 'ac2': 'ac', 'ac3': 'ac', 'S31repeat': 'S31'}
COLORS = dict(ab='#0072b2', cb='#009e73', ac='#d55e00', ac_loose='#999999')
LABELS = dict(ab='P2=a, P3=b', cb='P2=c, P3=b', ac='P2=a, P3=c (tight)',
              ac_loose='P2=a, P3=c (partly tightened)')


def format_axis(ax, ylabel):
    ax.set(xlabel='Frequency (GHz)', ylabel=ylabel, xlim=(5.3, 6.3))
    ax.axvline(5.8, color='#cccccc', ls=':', lw=1)
    ax.grid(alpha=.25)
    ax.legend(fontsize=8)


def save(fig, name):
    fig.savefig(OUT/name, dpi=170)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = {key: load(SOURCE/file) for key, file in FILES.items()}
    f = data['S21'][0]
    assert len(f) == 1001 and np.allclose(f[[0, -1]], [5.3, 6.3])
    assert all(np.array_equal(value[0], f) for value in data.values())
    y = {key: value[1][:, 0 if key == 'S11' else 1] for key, value in data.items()}
    # Reverse columns in NanoVNA exports are placeholders, not measured reciprocity.
    assert all(np.all(value[1][:, 2:] == 0) for key, value in data.items() if key != 'S11')
    run = wide_run()
    with np.load(run/'raw.npz') as raw:
        sf, s = raw['f'].reshape(-1)/1e9, raw['Smat50'].copy()
    nominal = db(s[:, :, 0])
    i = int(np.argmin(abs(f-5.8)))
    si = int(np.argmin(abs(sf-5.8)))
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), constrained_layout=True)
    for col, (key, ax) in enumerate(zip(['S11', 'S21', 'S31', 'ab'], axes.flat)):
        ax.plot(sf, nominal[:, col], 'o:', color='#333333', label='EMerge · εr=4.4, 2.5 mm lid')
        add_matched(ax,col=col)
        if col == 3:
            for arrangement in COLORS:
                ax.plot(f, db(y[arrangement]), color=COLORS[arrangement], lw=1,
                        ls=':' if arrangement == 'ac_loose' else '-', label=LABELS[arrangement])
        else:
            ax.plot(f, db(y[key]), color='#0072b2', lw=1, label='Measured coupon')
        ax.set_title(['S11 — three external loads', 'S21 — through',
                      'S31 — coupled', 'S41 — isolated'][col])
        format_axis(ax, f'S{col+1}1 (dB)')
    fig.suptitle('Horizontal revision B: connector-plane measurement versus simulated coupler core\n'
                 'Different reference planes; raw measurements, no loss correction')
    save(fig, 'comparison.png')

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), constrained_layout=True)
    axes[0].plot(sf, nominal[:, 2]-nominal[:, 3], 'o:', color='#333333', label='EMerge · εr=4.4, 2.5 mm lid')
    add_matched(axes[0])
    for key in COLORS:
        axes[0].plot(f, db(y['S31'])-db(y[key]), color=COLORS[key], lw=1,
                     ls=':' if key == 'ac_loose' else '-', label=LABELS[key])
        if key != 'ab':
            axes[1].plot(f, db(y[key])-db(y['ab']), color=COLORS[key], lw=1,
                         ls=':' if key == 'ac_loose' else '-', label=LABELS[key])
    axes[0].set_title('Apparent directivity: one coupling trace / each isolation trace')
    axes[1].set_title('Change from P2=a, P3=b isolation')
    format_axis(axes[0], 'S31 − S41 (dB)')
    format_axis(axes[1], 'ΔS41 (dB)')
    save(fig, 'load_sensitivity.png')

    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2), constrained_layout=True)
    for ax, keys, title in zip(axes, [('ab', 'ab2'), ('ac', 'ac2', 'ac3'),
                                     ('S31', 'S31repeat', 'S31ab')],
                               ['Isolation: P2=a / P3=b', 'Isolation: P2=a / P3=c, tight',
                                'Coupling: repeat and load swap']):
        for n, key in enumerate(keys):
            label = ('P2=a / P4=b' if key == 'S31ab' else
                     ('P2=a / P4=c, ' if key.startswith('S31') else '')+f'measurement {n+1}')
            ax.plot(f, db(y[key]), lw=1, label=label)
        ax.set_title(title, fontsize=11)
        format_axis(ax, 'S31 (dB)' if keys[0] == 'S31' else 'S41 (dB)')
    save(fig, 'repeatability.png')
    repeat_stats = {}
    for key, base in REPEATS.items():
        delta = db(y[key])-db(y[base])
        repeat_stats[key] = dict(reference=base, delta_5p8GHz_dB=float(delta[i]),
                                 median_absolute_delta_dB=float(np.median(abs(delta))),
                                 max_absolute_delta_dB=float(np.max(abs(delta))))

    # Equal feed routes checked directly from board segments. These lengths end
    # at pad centres and include the underlying track through the taper area.
    board_text = BOARD.read_text(encoding='utf-8')
    routes = {}
    for j in [7, 9, 8, 10, 1]:
        length = 0.
        for block in re.findall(r'\n\t\(segment\b.*?\n\t\)', board_text, re.S):
            if f'(net "Net-(J{j}-In)")' in block:
                a = np.fromstring(re.search(r'\(start ([^)]+)\)', block).group(1), sep=' ')
                b = np.fromstring(re.search(r'\(end ([^)]+)\)', block).group(1), sep=' ')
                length += np.linalg.norm(a-b)
        routes[f'J{j}'] = float(length)
    assert np.allclose([routes[f'J{j}'] for j in [7, 9, 8, 10]], 25.8236551084)
    assert np.isclose(routes['J1'], 14.8)
    delta_length = routes['J7']+routes['J9']-routes['J1']
    prefix = 'coupon_revB_7628_horizontal_'
    short = load(MEAS/(prefix+'10mm_5.3_6.3GHz_nanoVNA.s2p'))
    assert np.array_equal(short[0], f)
    extracts = {}
    line_sources = []
    for length, turns in [(40, 1), (90, 3)]:
        file = MEAS/(prefix+f'{length}mm_5.3_6.3GHz_nanoVNA.s2p')
        line_sources.append(file)
        extracts[length] = derive(load(file), short, (length-10)/1000, turns)
    cross = json.loads((HERE/'coupon_10mm/result_line_cross_section.json').read_text())
    eps0 = next(row['eps_eff'] for row in cross['rows'] if row['label'] == cross['selected'])
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), constrained_layout=True)
    for key, col in [('S21', 1), ('S31', 2)]:
        ax = axes[col-1]
        ax.plot(f, db(y[key]), color='#0072b2', lw=1, label='Measured coupler coupon')
        ax.plot(sf, nominal[:, col], 'o:', color='#333333', label='EMerge · εr=4.4, 2.5 mm lid')
        add_matched(ax,col=col)
        for length, color in [(40, '#d55e00'), (90, '#009e73')]:
            # Add measured 10-mm launch pair and only the extra external route.
            estimate = np.interp(f, sf, nominal[:, col])+db(short[1][:, 1])-extracts[length]['attenuation']*delta_length
            ax.plot(f, estimate, color=color, lw=1, label=f'Core + 10 mm coupon + extra route ({length}/10 loss)')
        ax.set_title(f'{key}: external-path loss estimate')
        format_axis(ax, f'{key} (dB)')
    save(fig, 'external_loss.png')

    # Electrical-length rescaling preserves the original sampled response.
    # It is deliberately not presented as an er-retuned FEM calculation.
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), constrained_layout=True)
    axes[0].axhline(eps0, color='#333333', ls='--', label='2-D single line, εr=4.5')
    for length, color in [(40, '#d55e00'), (90, '#009e73')]:
        eps = extracts[length]['eps']
        ratio = np.sqrt(np.median(eps)/eps0)
        axes[0].plot(f, eps, color=color, lw=1, label=f'Measured {length}/10 mm')
        shifted_f = sf/ratio
        axes[1].plot(shifted_f, nominal[:, 2]-nominal[:, 3], 'o-', color=color,
                     label=f'Electrical-length illustration ({length}/10 mm)')
    axes[1].plot(sf, nominal[:, 2]-nominal[:, 3], 'o:', color='#333333', label='EMerge · εr=4.4, 2.5 mm lid')
    add_matched(axes[1])
    axes[1].plot(f, db(y['S31'])-db(y['ab']), color='#0072b2', label='Measured, P2=a/P3=b isolation')
    axes[0].set_title('Straight lines: phase-derived effective permittivity', fontsize=11)
    axes[1].set_title('A frequency shift alone leaves a large gap', fontsize=11)
    format_axis(axes[0], 'Effective permittivity εeff')
    format_axis(axes[1], 'Directivity / apparent directivity (dB)')
    save(fig, 'electrical_length.png')

    load_summary, load_section, load_files = analyse_loads(
        SOURCE, OUT, f, sf, s, short, extracts, delta_length, y)
    vertical_section, vertical_summary, vertical_files = compare_vertical_coupler(
        MEAS, OUT, f, sf, nominal, y)

    stats = {}
    for key in FILES:
        values = db(y[key])
        stats[key] = dict(at_5p8GHz_dB=float(values[i]), min_dB=float(values.min()),
                          max_dB=float(values.max()), file=FILES[key])
        if key in COLORS:
            directivity = db(y['S31'])-values
            stats[key]['apparent_directivity_5p8GHz_dB'] = float(directivity[i])
            stats[key]['minimum_apparent_directivity_dB'] = float(directivity.min())
    paths = [SOURCE/name for name in FILES.values()]+line_sources+load_files+vertical_files+[
        MEAS/(prefix+'10mm_5.3_6.3GHz_nanoVNA.s2p'), BOARD, run/'raw.npz',
        HERE/'coupon_10mm/result_line_cross_section.json']
    summary = dict(measured=stats, repeats=repeat_stats, load_characterization=load_summary,
                   vertical_comparison=vertical_summary,
                   core_5p8GHz_dB=nominal[si].tolist(),
                   external_path_estimate_5p8GHz_dB={str(l): {
                       key: float(nominal[si, col]+db(short[1][i, 1])-e['attenuation'][i]*delta_length)
                       for key, col in [('S21', 1), ('S31', 2)]}
                       for l, e in extracts.items()},
                   route_segment_lengths_mm=routes, extra_route_vs_10mm_mm=delta_length,
                   straight_line_diagnostics={str(l): dict(
                       median_attenuation_dB_per_cm=float(np.median(e['attenuation'])*10),
                       attenuation_at_5p8GHz_dB_per_cm=float(e['attenuation'][i]*10),
                       median_eps_eff=float(np.median(e['eps'])),
                       frequency_scale=float(np.sqrt(np.median(e['eps'])/eps0)))
                       for l, e in extracts.items()},
                   source_sha256={p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                                  for p in paths})
    (OUT/'metrics.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    # Figures and numbers only: the note is archived and no longer generated.
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
