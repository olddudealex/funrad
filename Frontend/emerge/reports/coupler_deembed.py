"""De-embed the SMA launches and feeds from the revision-B coupler measurements.

Run from Frontend/emerge: python -m reports.coupler_deembed
No EM solve. Uses the measured 10/40/90 mm line coupons, the measured loads,
and the forward-only two-port coupler files.

Model
-----
* Every SMA launch, from the calibrated connector plane to the track pad
  centre, is one reciprocal two-port E = [[e00, sqrt(t)], [sqrt(t), e11]].
  All launches are assumed identical (same footprint, connector and order).
* Track between pad centres is a matched line exp(-gamma*l). Its
  characteristic impedance is the reference impedance (TRL convention).
* The VNA receiver presents an unknown match Gr, fitted per session. Source
  match is corrected by the one-port calibration.
* The coupler core is lossy, reciprocal and mirror-symmetric in both axes:
  four complex values S11, S21, S31, S41 per frequency.
Everything is solved independently at each frequency; the launch terms are
then smoothed over 51 points (50 MHz).
"""
from pathlib import Path
import hashlib
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import least_squares
from scipy.signal import savgol_filter

from coupon_10mm.report_revb_measurements import load, db

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
VAULT = ROOT/'Notes/FunRad'
REPORT = VAULT/'Frontend/Coupler/Coupler Connector De-embedding.md'
OUT = REPORT.parent/'assets/deembedding'
MEAS = VAULT/'Frontend/Coupon/measurements'
HSRC = MEAS/'coupler_coupon_revB_7628_horizontal'
VSRC = MEAS/'coupler_coupon_revB_7628_vertical'
FEM48 = VAULT/'Frontend/Coupler/assets/half_wave/comb_er4p8_wave_50ohm.s4p'
C0 = 299792458.0
# Pad-centre routes read from the coupon board (see coupler_measurements.py).
LINES = {'10mm': 14.8e-3, '40mm': 44.8e-3, '90mm': 94.8e-3}
FEED = 25.8236551084e-3
BAND = (5.725, 5.875)

H_FILES = [  # file, receiver port (None = one-port), external loads {port: letter}
    ('S11_(loads_2a_3b_4c).s1p', None, {2: 'a', 3: 'b', 4: 'c'}),
    ('S21_(loads_3b_4c).s2p', 2, {3: 'b', 4: 'c'}),
    ('S31_(loads_2a_4c).s2p', 3, {2: 'a', 4: 'c'}),
    ('S31_(loads_2a_4c)_2.s2p', 3, {2: 'a', 4: 'c'}),
    ('S31_(loads_2a_4b).s2p', 3, {2: 'a', 4: 'b'}),
    ('S41_(loads_2a_3b).s2p', 4, {2: 'a', 3: 'b'}),
    ('S41_(loads_2a_3b)_2.s2p', 4, {2: 'a', 3: 'b'}),
    ('S41_(loads_2c_3b).s2p', 4, {2: 'c', 3: 'b'}),
    ('S41_(loads_2a_3c-tightened-fully).s2p', 4, {2: 'a', 3: 'c'}),
    ('S41_(loads_2a_3c-tightened-fully)_2.s2p', 4, {2: 'a', 3: 'c'}),
    ('S41_(loads_2a_3c-tightened-fully)_3.s2p', 4, {2: 'a', 3: 'c'}),
]
V_FILES = [
    ('S21_(loads_3b_4c).s2p', 2, {3: 'b', 4: 'c'}),
    ('S31_(loads_2a_4c).s2p', 3, {2: 'a', 4: 'c'}),
    ('S31_(loads_2b_4c).s2p', 3, {2: 'b', 4: 'c'}),
    ('S41_(loads_2a_3c).s2p', 4, {2: 'a', 3: 'c'}),
    ('S41_(loads_2b_3c).s2p', 4, {2: 'b', 3: 'c'}),
]


def smooth(v, n=51):
    return savgol_filter(v.real, n, 2)+1j*savgol_filter(v.imag, n, 2)


def cplx(z, k):
    return z[2*k]+1j*z[2*k+1]


def stack(e):
    e = np.asarray(e)
    return np.r_[e.real, e.imag]


# ---------------------------------------------------------------- line coupons
def line_data(prefix='coupon_revB_7628_horizontal_'):
    data, sources = {}, []
    for key in LINES:
        two = MEAS/f'{prefix}{key}_5.3_6.3GHz_nanoVNA.s2p'
        one = MEAS/f'{prefix}{key}_5.3_6.3GHz_nanoVNA_terminated.s1p'
        f, s2 = load(two)
        f1, s1 = load(one)
        assert np.array_equal(f, f1) and len(f) == 1001
        data[key] = (s2[:, 0], s1[:, 0], s2[:, 1])  # S11 with receiver, S11 terminated, S21
        sources += [two, one]
    return f, data, sources


def line_model(e00, e11, t, gamma, gr, length):
    """S11 with the receiver on port 2, S11 with an ideal load, received S21."""
    x = np.exp(-gamma*length)
    loop = 1-e11*e11*x*x
    s11t = e00+t*x*x*e11/loop
    s21 = t*x/loop
    gb = e11+t*gr/(1-e00*gr)
    gl = x*x*gb
    s11r = e00+t*gl/(1-e11*gl)
    return s11r, s11t, s21/(1-s11t*gr)


def fit_launch(f, data, keys):
    """Per-frequency launch, line and receiver fit; returns smoothed terms."""
    w = 2*np.pi*f*1e9
    beta = w[0]*np.sqrt(3.4)/C0
    gamma0 = 0.35/8.686*100+1j*beta
    t0 = data['10mm'][2][0]/np.exp(-gamma0*LINES['10mm'])
    z = stack([0, 0, t0, gamma0, 0]).reshape(2, 5).T.reshape(-1)
    rows, rms = [], []
    for i in range(len(f)):
        meas = np.concatenate([[data[k][0][i], data[k][1][i], data[k][2][i]] for k in keys])

        def residual(p):
            terms = [cplx(p, k) for k in range(5)]
            model = np.concatenate([line_model(*terms, LINES[k]) for k in keys])
            return stack(model-meas)
        sol = least_squares(residual, z, xtol=1e-12, ftol=1e-12)
        z = sol.x
        rows.append([cplx(z, k) for k in range(5)])
        rms.append(np.sqrt(np.mean(sol.fun**2)))
    rows = np.array(rows)
    out = dict(zip(['e00', 'e11', 't', 'gamma', 'gr'], [smooth(rows[:, k]) for k in range(5)]))
    out['raw'] = rows
    out['rms'] = np.array(rms)
    return out


def holdout(f, data, launch, key):
    model = line_model(launch['e00'], launch['e11'], launch['t'], launch['gamma'], launch['gr'], LINES[key])
    return [db(m)-db(d) for m, d in zip(model, data[key])], model


# ------------------------------------------------------------------- coupler
def core_matrix(a, b, c, d):
    return np.array([[a, b, c, d], [b, a, d, c], [c, d, a, b], [d, c, b, a]])


def embed(core, f11, f22, t):
    """Four equal fixtures (port 1 = connector) around a four-port core."""
    eye = np.eye(4)
    f11, f22, t = (np.broadcast_to(v, 4) for v in (f11, f22, t))
    root = np.diag(np.sqrt(t))
    return np.diag(f11)+root@core@np.linalg.inv(eye-np.diag(f22)@core)@root


def terminate(s, keep, gammas):
    other = [p for p in range(4) if p not in keep]
    if not other:
        return s[np.ix_(keep, keep)]
    g = np.diag([gammas[p] for p in other])
    sbb = s[np.ix_(other, other)]
    return s[np.ix_(keep, keep)]+s[np.ix_(keep, other)]@g@np.linalg.solve(
        np.eye(len(other))-sbb@g, s[np.ix_(other, keep)])


def observe(s, files, loads, i, gr):
    out = []
    for _, rx, ext in files:
        g = {p-1: loads[l][i] for p, l in ext.items()}
        if rx is None:
            out.append(terminate(s, [0], g)[0, 0])
            continue
        two = terminate(s, [0, rx-1], g)
        out.append(terminate(s, [0], {**g, rx-1: gr})[0, 0])
        out.append(two[1, 0]/(1-two[1, 1]*gr))
    return np.array(out)


def coupler_data(folder, files):
    values, sources = [], []
    for name, rx, _ in files:
        _, s = load(folder/name)
        sources.append(folder/name)
        values.append(s[:, :1] if rx is None else s[:, :2])
    return np.concatenate(values, axis=1), sources


def fixture(launch, scale=1.0, e11_phase=0.0):
    x2 = np.exp(-2*launch['gamma']*FEED)
    return (scale*launch['e00'], scale*launch['e11']*np.exp(1j*e11_phase)*x2, launch['t']*x2)


def solve_core(f, meas, files, loads, fix):
    z = np.array([0.01, 0, -0.9, 0.1, 0, -0.17, 0, 0.005, 0, 0])
    rows, rms = [], []
    for i in range(len(f)):
        f11, f22, t = (v[i] for v in fix)

        def residual(p):
            s = embed(core_matrix(*[cplx(p, k) for k in range(4)]), f11, f22, t)
            return stack(observe(s, files, loads, i, cplx(p, 4))-meas[i])
        sol = least_squares(residual, z, x_scale='jac')
        z = sol.x
        rows.append([cplx(z, k) for k in range(5)])
        rms.append(np.sqrt(np.mean(sol.fun**2)))
    rows = np.array(rows)
    return dict(S11=rows[:, 0], S21=rows[:, 1], S31=rows[:, 2], S41=rows[:, 3], gr=rows[:, 4],
                rms=np.array(rms))


def required_launch(f, meas, files, loads, launch, fem_f, fem_s):
    """Keep the FEM core; fit one free core-side launch reflection per port."""
    rows = []
    x2 = np.exp(-2*launch['gamma']*FEED)
    for k, fv in enumerate(fem_f):
        i = int(np.argmin(abs(f-fv)))
        core = fem_s[k]

        def pred(e11s, gr):
            s = embed(core, launch['e00'][i], e11s*x2[i], launch['t'][i]*x2[i])
            return observe(s, files, loads, i, gr)

        def free(p):
            return stack(pred(p[0:4]+1j*p[4:8], p[8]+1j*p[9])-meas[i])

        def fixed(p):
            return stack(pred(np.full(4, launch['e11'][i]), p[0]+1j*p[1])-meas[i])
        start = np.r_[np.full(4, launch['e11'][i].real), np.full(4, launch['e11'][i].imag), 0, 0]
        best = min((least_squares(free, start+np.r_[np.random.default_rng(n).normal(0, .1, 8), 0, 0])
                    for n in range(12)), key=lambda s: s.cost)
        line = least_squares(fixed, [0, 0])
        rows.append(dict(f_GHz=float(fv),
                         required_e11_dB=[float(v) for v in db(best.x[0:4]+1j*best.x[4:8])],
                         line_coupon_e11_dB=float(db(launch['e11'][i])),
                         rms_free_launches=float(np.sqrt(np.mean(best.fun**2))),
                         rms_line_coupon_launches=float(np.sqrt(np.mean(line.fun**2)))))
    return rows


def read_s4p(path):
    rows = [l.split('!')[0] for l in path.read_text().splitlines() if not l.startswith(('!', '#'))]
    v = np.array(' '.join(rows).split(), float).reshape(-1, 33)
    return v[:, 0], (v[:, 1::2]+1j*v[:, 2::2]).reshape(-1, 4, 4)


def band_stats(f, d):
    m = (f >= BAND[0]-1e-9) & (f <= BAND[1]+1e-9)
    i = int(np.argmin(abs(f-5.8)))
    return dict(at_5p8GHz_dB=float(d[i]), band_min_dB=float(d[m].min()), band_median_dB=float(np.median(d[m])))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ------------------------------------------------------------------- figures
def axis(ax, ylabel, title=None):
    ax.set(xlabel='Frequency (GHz)', ylabel=ylabel, xlim=(5.3, 6.3))
    if title:
        ax.set_title(title, fontsize=10)
    ax.axvspan(*BAND, color='#dddddd', alpha=.3, lw=0)
    ax.axvline(5.8, color='#aaaaaa', ls=':', lw=.8)
    ax.grid(alpha=.25)
    ax.legend(fontsize=7)


def save(fig, name):
    fig.savefig(OUT/name, dpi=170)
    plt.close(fig)


VARIANTS = [  # name, line subset, reflection scale, e11 phase (rad)
    ('Nominal: 10+40+90 mm lines', ('10mm', '40mm', '90mm'), 1.0, 0.0),
    ('Lines 10+90 mm only', ('10mm', '90mm'), 1.0, 0.0),
    ('Lines 10+40 mm only', ('10mm', '40mm'), 1.0, 0.0),
    ('Lines 40+90 mm only', ('40mm', '90mm'), 1.0, 0.0),
    ('Launch reflections removed', ('10mm', '40mm', '90mm'), 0.0, 0.0),
    ('Launch reflections ×1.5', ('10mm', '40mm', '90mm'), 1.5, 0.0),
    ('Core-side reflection phase +60°', ('10mm', '40mm', '90mm'), 1.0, np.pi/3),
    ('Core-side reflection phase −60°', ('10mm', '40mm', '90mm'), 1.0, -np.pi/3),
]


CACHE = HERE/'results_deembed'


def _launch_job(keys):
    f, lines, _ = line_data()
    return keys, fit_launch(f, lines, keys)


def _core_job(job):
    name, orientation, keys, scale, phase, ideal_loads = job
    f, lines, _ = line_data()
    launch = fit_launch(f, lines, keys) if not isinstance(keys, dict) else keys
    loads = {k: load(HSRC/f'S11_load_{k}.s1p')[1][:, 0] for k in 'abc'}
    if ideal_loads:
        loads = {k: np.zeros_like(v) for k, v in loads.items()}
    folder, files = (HSRC, H_FILES) if orientation == 'h' else (VSRC, V_FILES)
    meas, _ = coupler_data(folder, files)
    return name, solve_core(f, meas, files, loads, fixture(launch, scale, phase))


def _cached(tag, inputs, compute):
    """Reuse a saved result when the script and every input file are unchanged."""
    CACHE.mkdir(exist_ok=True)
    key = hashlib.sha256(json.dumps([sha(Path(__file__))]+[sha(p) for p in inputs]+[tag]).encode()).hexdigest()[:16]
    path = CACHE/f'{key}.npy'
    if path.exists():
        return np.load(path, allow_pickle=True).item()
    value = compute()
    np.save(path, value, allow_pickle=True)
    return value


def main():
    from concurrent.futures import ProcessPoolExecutor
    OUT.mkdir(parents=True, exist_ok=True)
    f, lines, sources = line_data()
    i58 = int(np.argmin(abs(f-5.8)))
    sources += [HSRC/f'S11_load_{k}.s1p' for k in 'abc']
    hmeas, hsrc = coupler_data(HSRC, H_FILES)
    vmeas, vsrc = coupler_data(VSRC, V_FILES)
    sources += hsrc+vsrc
    nominal_keys = ('10mm', '40mm', '90mm')
    jobs = [(n, 'h', k, s, p, False) for n, k, s, p in VARIANTS]
    jobs += [('Vertical, November load reflections', 'v', nominal_keys, 1.0, 0.0, False),
             ('Vertical, ideal loads', 'v', nominal_keys, 1.0, 0.0, True)]

    def compute():
        with ProcessPoolExecutor(max_workers=min(8, len(jobs))) as pool:
            launches = dict(pool.map(_launch_job, sorted({j[2] for j in jobs})))
            solved = dict(pool.map(_core_job, jobs))
        return dict(launches=launches, solved=solved)
    store = _cached('all', sources, compute)
    launches, solved = store['launches'], store['solved']
    for keys, launch in launches.items():
        print('launch fit', keys, 'median rms', float(np.median(launch['rms'])), flush=True)
    results = {n: solved[n] for n, *_ in VARIANTS}
    vertical = {n: solved[n] for n in ['Vertical, November load reflections', 'Vertical, ideal loads']}
    for name, r in {**results, **vertical}.items():
        print(name.encode('ascii', 'replace').decode(), 'D@5.8',
              round(float(db(r['S31'][i58])-db(r['S41'][i58])), 2), flush=True)
    nominal = launches[nominal_keys]
    hold_err, hold_model = holdout(f, lines, launches[('10mm', '90mm')], '40mm')
    loads = {k: load(HSRC/f'S11_load_{k}.s1p')[1][:, 0] for k in 'abc'}
    fem_f, fem_s = read_s4p(FEM48)
    required = _cached('required', sources+[FEM48],
                       lambda: required_launch(f, hmeas, H_FILES, loads, nominal, fem_f, fem_s))
    from reports.coupler_prediction import wide_run
    with np.load(wide_run()/'raw.npz') as raw:
        f44, s44 = raw['f'].reshape(-1)/1e9, raw['Smat50'].copy()

    def raw_trace(name):  # column of the received wave in the concatenated array
        col = 0
        for n, rx, _ in H_FILES:
            if n == name:
                return hmeas[:, col+1]
            col += 1 if rx is None else 2
    raw_ac = db(raw_trace('S31_(loads_2a_4c).s2p'))-db(raw_trace('S41_(loads_2a_3c-tightened-fully).s2p'))

    # --- Figure 1: launch extraction and hold-out check
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.4), constrained_layout=True)
    ax = axes[0, 0]
    ax.plot(f, db(nominal['e00']), label='e00: connector side')
    ax.plot(f, db(nominal['e11']), label='e11: track side')
    ax.plot(f, db(nominal['gr']), color='#999999', label='VNA receiver match, 1 Nov session')
    axis(ax, 'Reflection (dB)', 'Fitted launch reflections (smoothed 50 MHz)')
    ax = axes[0, 1]
    ax.plot(f, -db(nominal['t'])/2, label='One launch, connector → pad centre')
    ax.plot(f, nominal['gamma'].real*8.686/100, label='Track attenuation (dB/cm)')
    axis(ax, 'Loss (dB, dB/cm)', 'Launch insertion loss and line attenuation')
    ax = axes[1, 0]
    for k, c in zip(LINES, ['#0072b2', '#d55e00', '#009e73']):
        ax.plot(f, db(lines[k][1]), color=c, lw=.8, label=f'{k} terminated S11, measured')
        model = line_model(nominal['e00'], nominal['e11'], nominal['t'], nominal['gamma'], nominal['gr'], LINES[k])
        ax.plot(f, db(model[1]), color=c, lw=1.4, ls='--', label=f'{k} fitted model')
    axis(ax, 'S11 (dB)', 'Terminated line reflection: measured and fitted')
    ax = axes[1, 1]
    ax.plot(f, db(lines['40mm'][2]), color='#d55e00', lw=.8, label='40 mm S21, measured')
    ax.plot(f, db(hold_model[2]), color='#333333', lw=1.3, ls='--', label='Predicted from 10+90 mm only')
    ax2 = ax.twinx()
    ax2.plot(f, db(lines['40mm'][1]), color='#8822aa', lw=.8, label='40 mm S11, measured')
    ax2.plot(f, db(hold_model[1]), color='#8822aa', lw=1.3, ls='--', label='S11 predicted from 10+90 mm')
    ax2.set_ylabel('S11 (dB)', color='#8822aa')
    ax2.legend(fontsize=7, loc='lower right')
    axis(ax, 'S21 (dB)', 'Hold-out: 40 mm coupon not used in the fit')
    save(fig, 'launch_fit.png')

    # --- Figure 2: de-embedded core S-parameters
    names = [n for n, *_ in VARIANTS]
    nom = results[names[0]]
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.4), constrained_layout=True)
    for ax, key, col in zip(axes.flat, ['S11', 'S21', 'S31', 'S41'], range(4)):
        stack_db = np.array([db(results[n][key]) for n in names])
        ax.fill_between(f, stack_db.min(0), stack_db.max(0), color='#0072b2', alpha=.18,
                        label='Range over 8 fixture variants')
        ax.plot(f, db(nom[key]), color='#0072b2', lw=1.1, label='De-embedded, nominal fixture')
        ax.plot(f44, db(s44[:, col, 0]), 'o--', color='#333333', ms=3, lw=1, label='FEM, εr 4.4 (design)')
        ax.plot(fem_f, db(fem_s[:, col, 0]), 's-', color='#d55e00', ms=3, lw=1, label='FEM, εr 4.8 (update)')
        axis(ax, f'{key} (dB)', f'Horizontal coupler core, {key}')
    axes[0, 1].set_ylim(-2, 1)
    save(fig, 'deembedded_core.png')

    # --- Figure 3: directivity
    fig, ax = plt.subplots(figsize=(10, 5), constrained_layout=True)
    dstack = np.array([db(results[n]['S31'])-db(results[n]['S41']) for n in names])
    ax.fill_between(f, dstack.min(0), dstack.max(0), color='#0072b2', alpha=.18, label='Horizontal, fixture-variant range')
    ax.plot(f, dstack[0], color='#0072b2', lw=1.3, label='Horizontal, de-embedded core')
    for (name, r), c in zip(vertical.items(), ['#009e73', '#66c2a5']):
        ax.plot(f, db(r['S31'])-db(r['S41']), color=c, lw=1.1, label=name)
    ax.plot(f, raw_ac, color='#999999', lw=.8, label='Horizontal raw apparent D (P2=a, P3/P4=c)')
    ax.plot(f44, db(s44[:, 2, 0])-db(s44[:, 3, 0]), 'o--', color='#333333', ms=3, label='FEM, εr 4.4')
    ax.plot(fem_f, db(fem_s[:, 2, 0])-db(fem_s[:, 3, 0]), 's-', color='#d55e00', ms=3, label='FEM, εr 4.8')
    ax.set_ylim(0, 40)
    axis(ax, 'Directivity S31 − S41 (dB)', 'Directivity after removing launches, feeds, loads and receiver match')
    save(fig, 'directivity.png')

    # --- Figure 4: required launches
    fig, ax = plt.subplots(figsize=(9, 4.4), constrained_layout=True)
    req = np.array([r['required_e11_dB'] for r in required])
    for p in range(4):
        ax.plot(fem_f, req[:, p], 'o-', ms=3, label=f'P{p+1}: needed to keep the εr 4.8 FEM core')
    ax.plot(fem_f, [r['line_coupon_e11_dB'] for r in required], 'k--', label='Extracted from line coupons')
    ax.axhline(0, color='#cc0000', lw=.8)
    ax.set(xlabel='Frequency (GHz)', ylabel='Track-side launch reflection (dB)',
           title='What launch mismatch would the FEM core need?')
    ax.grid(alpha=.25)
    ax.legend(fontsize=7)
    save(fig, 'required_launch.png')

    summary = dict(
        line_fit=dict(median_rms=float(np.median(nominal['rms'])),
                      e00_dB_range=[float(db(nominal['e00']).min()), float(db(nominal['e00']).max())],
                      e11_dB_range=[float(db(nominal['e11']).min()), float(db(nominal['e11']).max())],
                      launch_IL_5p8_dB=float(-db(nominal['t'][i58])/2),
                      attenuation_5p8_dB_per_cm=float(nominal['gamma'][i58].real*8.686/100),
                      eps_eff_5p8=float((nominal['gamma'][i58].imag*C0/(2*np.pi*f[i58]*1e9))**2),
                      receiver_match_5p8_dB=float(db(nominal['gr'][i58])),
                      holdout_40mm_median_abs_error_dB=dict(
                          S11_with_receiver=float(np.median(abs(hold_err[0]))),
                          S11_terminated=float(np.median(abs(hold_err[1]))),
                          S21=float(np.median(abs(hold_err[2]))))),
        horizontal={n: dict(directivity=band_stats(f, db(r['S31'])-db(r['S41'])),
                            S31=band_stats(f, db(r['S31'])), S41=band_stats(f, db(r['S41'])),
                            S21=band_stats(f, db(r['S21'])), S11=band_stats(f, db(r['S11'])),
                            median_fit_rms=float(np.median(r['rms'])),
                            receiver_match_5p8_dB=float(db(r['gr'][i58])))
                    for n, r in results.items()},
        vertical={n: dict(directivity=band_stats(f, db(r['S31'])-db(r['S41'])),
                          S31=band_stats(f, db(r['S31'])), S41=band_stats(f, db(r['S41'])),
                          median_fit_rms=float(np.median(r['rms'])))
                  for n, r in vertical.items()},
        raw_apparent_directivity_ac=band_stats(f, raw_ac),
        fem_er4p8_directivity=band_stats(fem_f, db(fem_s[:, 2, 0])-db(fem_s[:, 3, 0])),
        required_launch=required,
        sources={str(p.relative_to(ROOT)): sha(p) for p in sources+[FEM48, Path(__file__)]},
    )
    (OUT/'metrics.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    np.savez_compressed(OUT/'deembedded_core.npz', f=f,
                        **{f'h_{k}': nom[k] for k in ['S11', 'S21', 'S31', 'S41']},
                        **{f'v_{k}': vertical['Vertical, November load reflections'][k]
                           for k in ['S11', 'S21', 'S31', 'S41']})
    print(json.dumps({k: v for k, v in summary.items() if k != 'sources'}, indent=1))


if __name__ == '__main__':
    main()
