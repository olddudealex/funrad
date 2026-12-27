"""December launch and coupler-core extraction used by the notes. No EM solve.

Differences from coupler_new_fixture / coupler_new_session_report:
* H_Line40mm_direct_termA.s1p is left out: its S11 disagrees with every other
  receiver-minus-A comparison (see load_check in the JSON).
* Load B and the VNA receiver are fitted from the coupler files. Only load A
  keeps its bench value, because an error common to A, B and the receiver
  cannot be separated from the launches.
* S21 is corrected by S21_DELAY_PS before every fit. The VNA's S21 reference does
  not match its S11 plane: the uncorrected launch violates energy conservation by
  about 100 degrees (see s21_reference). The offset rotates e11 one to one.
* phase_test() replaces only the track-side launch reflection e11 by the EMerge
  launch, at several phase offsets: the result depends strongly on that phase.
* launch_limit() does the opposite: it puts the launches around the simulated
  core and predicts the directivity that a measurement would show.
Writes numbers only; it never edits a note.
Run from Frontend/emerge: python -m reports.coupler_core
"""
import hashlib
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from .coupler_deembed import ROOT, FEED
from .coupler_new_fixture import SUBSETS, predict, remove_fixture, terms
from .coupler_new_session import DEST, SOURCE, disc, load, matrix, observe, read, seed, db

BAD = (40, 'direct')          # terminated S11 only; its S11/S21 with the VNA stay in
TARGET = (5.725, 5.875)
S21_DELAY_PS = 23.5           # files have this much too much S21 delay relative to the S11 plane
DELAY_TEST_PS = (0, 20, 27)   # uncorrected, and the plausible range
COUPLED, ISOLATED = np.array([2, 3, 0, 1]), np.array([3, 2, 1, 0])
DIRECTIONS = ('direct', 'reverse')


def load_a():
    f, s = load(SOURCE/'S11-load-A.s1p')
    return f, s[:, 0]


def s21_correction(f_ghz, delay_ps):
    return np.exp(2j*np.pi*np.asarray(f_ghz)*delay_ps*1e-3)


def conservation_error(s11, s22, t):
    """phase(S11)+phase(S22)-2 phase(S21)-180 deg; zero for a lossless reciprocal two-port."""
    return np.angle(-s11*s22/t)


def s21_reference(f, params):
    """Extra S21 delay (ps) that explains the conservation error of an uncorrected fit.

    An S21 file factor c = exp(-j w d) is absorbed by the fit as t -> t c and
    e11 -> e11/c, so the error is 2 w d. No simulation is used.
    """
    e00, e11, t = np.array([terms(p)[:3] for p in params]).T
    error = np.unwrap(conservation_error(e00, e11, t))
    delay = error/(4*np.pi*f)*1e3
    return dict(used_ps=S21_DELAY_PS, estimate_ps=np.median(delay), range_10_90_ps=np.percentile(delay, [10, 90]).tolist(),
                conservation_error_deg_median=np.degrees(np.median(error)), rotation_of_e11_deg_5p8=360*5.8*S21_DELAY_PS*1e-3)


def line_files():
    """{(length, direction): (S11 with VNA, S21 with VNA, S11 with load A)}, as recorded"""
    out = {}
    for length in (10, 40, 90):
        for d in DIRECTIONS:
            s = load(SOURCE/f'H_Line{length}mm_{d}.s2p')[1]
            r = load(SOURCE/f'H_Line{length}mm_{d}_termA.s1p')[1]
            out[length, d] = np.column_stack([s[:, 0], s[:, 1], r[:, 0]])
    return out


def launch_fit(name, delay=S21_DELAY_PS):
    """One shared launch per frequency from the chosen line lengths."""
    old = np.load(DEST/'line_fixture_diagnostic.npz')
    f, ga = load_a()
    idx = old['indices']
    data = line_files()
    keys = [(l, d) for l in SUBSETS[name] for d in DIRECTIONS]
    lengths = np.array([(l+4.8)/1000 for l, _ in keys])
    weight = np.ones((len(keys), 3))
    for row, key in enumerate(keys):
        if key == BAD:
            weight[row, 2] = 0
    lower = np.full(10, -np.inf)
    lower[[6, 7]] = 0
    used = 2*weight.sum()
    params, rms = [], []
    for j, i in enumerate(idx):
        y = np.array([data[k][i] for k in keys])
        c = s21_correction(f[i], delay)
        y[:, 1] *= c

        def residual(p):
            z = ((predict(p, lengths, ga[i])-y)*weight).ravel()
            return np.r_[z.real, z.imag]
        start = old[name+'_params'][j].copy()          # from uncorrected data: rotate e11 and t
        for a in (2, 4):
            z = (start[a]+1j*start[a+1])*c
            start[a], start[a+1] = z.real, z.imag
        starts = [start]+([params[-1]] if params else [])
        best = min((least_squares(residual, p, bounds=(lower, np.full(10, np.inf)), max_nfev=400)
                    for p in starts), key=lambda r: r.cost)
        params.append(best.x)
        rms.append(np.sqrt(np.sum(best.fun**2)/used))
    return name, np.array(params), np.array(rms)


def fit_board(configs, y, ga, bench_b, previous=None):
    """One frequency: reciprocal 4-port, receiver and load B; load A is given."""
    def residual(p):
        z = (observe(matrix(p), disc(p[20]+1j*p[21]), configs, ga, disc(p[22]+1j*p[23]))-y).ravel()
        return np.r_[z.real, z.imag]
    starts = [np.r_[seed(configs, y, 0j), bench_b.real, bench_b.imag]]
    if previous is not None:
        starts.append(previous)
    return min((least_squares(residual, p, max_nfev=400) for p in starts), key=lambda r: r.cost)


def coupler_fit(board, delay=S21_DELAY_PS):
    """Connector-plane network, load B and receiver at every fitted frequency."""
    f, configs, y, _ = read(board)
    y = y*np.stack([np.ones(len(f)), s21_correction(f, delay)], axis=-1)[:, None]
    _, ga = load_a()
    gb = load(SOURCE/'S11-load-B.s1p')[1][:, 0]
    rows, previous = [], None
    for i in np.load(DEST/'line_fixture_diagnostic.npz')['indices']:
        best = fit_board(configs, y[i], ga[i], gb[i], previous)
        p = previous = best.x
        rows.append((matrix(p), disc(p[22]+1j*p[23]), disc(p[20]+1j*p[21]), np.sqrt(np.mean(best.fun**2))))
    return (board, *map(np.array, zip(*rows)))


def directivity(s):
    p = np.arange(4)
    return db(s[:, COUPLED, p])-db(s[:, ISOLATED, p])


def raw_ratio(board):
    """Isolated / coupled, straight from the files; both load orders averaged."""
    f, configs, y, _ = read(board)
    return (f, *file_ratio(configs, y))


def file_ratio(configs, y):
    find = lambda src, rx: [n for n, c in enumerate(configs) if c[0] == src and c[1] == rx]
    ratio = [np.mean([y[:, n, 1] for n in find(p, ISOLATED[p])], axis=0)
             / y[:, find(p, COUPLED[p])[0], 1] for p in range(4)]
    through = [y[:, find(p, [1, 0, 3, 2][p])[0], 1] for p in range(4)]
    return np.array(ratio).T, np.array(through).T


def split_leakage(f, ratio, through):
    """ratio = constant + echo.  The echo has the round-trip phase of the through path.

    An unknown extra delay of the echo is scanned; the spread over delays that
    fit almost equally well is reported instead of a single precise value.
    """
    trials = []
    for tau in np.arange(-.3, .601, .05):
        m = np.column_stack([np.ones(len(f)), through*np.exp(-2j*np.pi*(f-5.8)*tau)])
        x = np.linalg.lstsq(m, ratio, rcond=None)[0]
        trials.append((np.sqrt(np.mean(abs(ratio-m@x)**2)), tau, x, m[:, 1]*x[1]))
    best = min(trials, key=lambda t: t[0])
    near = [t for t in trials if t[0] < 1.15*best[0]]
    return dict(constant=best[2][0], echo=best[3], tau=best[1], rms=best[0],
                constant_range=[min(abs(t[2][0]) for t in near), max(abs(t[2][0]) for t in near)])


def phase_test(f, launch, networks):
    """Core ratio with EMerge's e11, rotated by fixed angles; all else as measured.

    A short core should give a nearly constant isolated/coupled ratio, so the
    scatter over 5.3-6.3 GHz indicates (it does not prove) a suitable launch.
    """
    from coupon_10mm.launch_extraction import simulated
    sim, p, k = simulated(), np.arange(4), np.argmin(abs(f-5.8))
    e11 = np.interp(f, sim['f']/1e9, sim['S22'].real)+1j*np.interp(f, sim['f']/1e9, sim['S22'].imag)
    arrays, rows = {}, {}
    for board, network in networks.items():
        for offset in (None, 0, 10, 20, 30, 40, 50):
            params = launch.copy()
            if offset is not None:
                z = e11*np.exp(1j*np.radians(offset))
                params[:, 2], params[:, 3] = z.real, z.imag
            core = np.array([remove_fixture(n, q) for n, q in zip(network, params)])
            ratio = (core[:, ISOLATED, p]/core[:, COUPLED, p]).mean(axis=1)
            name = 'measured' if offset is None else f'emerge_{offset:+d}deg'
            if offset in (0, 20):
                arrays[f'{board}_{name}_core'] = core
            rows[f'{board} {name}'] = dict(D_5p8=directivity(core)[k].tolist(), mean_ratio=abs(ratio.mean()),
                                           scatter=np.sqrt(np.mean(abs(ratio-ratio.mean())**2)))
    return arrays, rows


def add_fixture(core, e00, e11, t, gamma):
    """Inverse of remove_fixture: four launches plus feeds around a core."""
    x2 = np.exp(-2*gamma*FEED)
    return e00*np.eye(4)+t*x2*core@np.linalg.inv(np.eye(4)-e11*x2*core)


def delay_test(f, launches, networks):
    """Launch and core for other S21 corrections; dicts keyed by delay and (board, delay)."""
    from coupon_10mm.launch_extraction import simulated
    sim, p, k = simulated(), np.arange(4), np.argmin(abs(f-5.8))
    band = (f >= TARGET[0]-1e-6) & (f <= TARGET[1]+1e-6)
    emerge = np.interp(f, sim['f']/1e9, sim['S22'].real)+1j*np.interp(f, sim['f']/1e9, sim['S22'].imag)
    rows = {}
    for delay, (params, rms) in sorted(launches.items()):
        e00, e11, t = np.array([terms(q)[:3] for q in params]).T
        rows[str(delay)] = row = dict(
            line_fit_rms_median=np.median(rms), S11_dB=db(e00[k]), S22_dB=db(e11[k]), S22_deg=np.degrees(np.angle(e11[k])),
            conservation_error_band_deg=np.degrees(np.angle(np.mean(np.exp(1j*conservation_error(e00, e11, t)[band])))),
            distance_to_emerge_S22=abs(e11[k]-emerge[k]))
        for board in 'HV':
            core = np.array([remove_fixture(n, q) for n, q in zip(networks[board, delay], params)])
            ratio = (core[:, ISOLATED, p]/core[:, COUPLED, p]).mean(axis=1)
            row[board] = dict(D_5p8=directivity(core)[k].tolist(), scatter=np.sqrt(np.mean(abs(ratio-ratio.mean())**2)))
    return rows


def launch_limit(f, launch, boards):
    """Directivity at 5.8 GHz that a perfect-as-designed core would show on our boards."""
    from coupon_10mm.launch_extraction import simulated
    from .coupler_solver_comparison import ASSETS
    i = np.argmin(abs(f-5.8))
    e00, measured, t, gamma, _ = terms(launch[i])
    sim = simulated()
    emerge = sim['S22'][np.argmin(abs(sim['f']-5.8e9))]
    z = np.load(ASSETS/'unshielded_emerge_network50.npz')
    core = z['Smat50'][np.argmin(abs(z['f']-(5.8e9 if z['f'].max() > 1e6 else 5.8)))]
    assert directivity(core[None]).min() > 20, 'not the comb coupler, or another port order'
    fa, ga = load_a()
    ga = ga[np.argmin(abs(fa-5.8))]
    rows = dict(core=directivity(core[None])[0].tolist())
    for name, e11 in (('no_reflection', 0), ('emerge', emerge), ('measured', measured),
                      ('emerge_half', emerge/2), ('measured_half', measured/2)):
        network = add_fixture(core, e00, e11, t, gamma)
        rows[name] = dict(perfect_loads=directivity(network[None])[0].tolist())
        for board, (gb, gr) in boards.items():
            configs = read(board)[1]
            ratio, _ = file_ratio(configs, observe(network, gr[i], configs, ga, gb[i])[None])
            rows[name][f'fitted_loads_{board}'] = (-db(ratio[0])).tolist()
    # Lowest directivity over every phase of e11, perfect loads: a target for the next launch.
    rows['worst_phase_D_by_e11_size'] = {
        str(size): min(directivity(add_fixture(core, e00, size*np.exp(1j*p), t, gamma)[None]).min()
                       for p in np.linspace(0, 2*np.pi, 73)) for size in (.2, .1, .05)}
    return rows


def load_check(data):
    """Receiver minus load A seen through each line, direct S11 difference / S21^2."""
    i = np.argmin(abs(load_a()[0]-5.8))
    return {f'{l} mm {d}': float(abs((v[i, 0]-v[i, 2])/v[i, 1]**2)) for (l, d), v in data.items()}


def main():
    with ProcessPoolExecutor(max_workers=8) as pool:
        launches = [pool.submit(launch_fit, n) for n in SUBSETS]
        boards = [pool.submit(coupler_fit, b) for b in 'HV']
        other = {d: pool.submit(launch_fit, 'all', d) for d in DELAY_TEST_PS}
        other_boards = {(b, d): pool.submit(coupler_fit, b, d) for b in 'HV' for d in DELAY_TEST_PS}
        launches = [x.result() for x in launches]
        boards = [x.result() for x in boards]
        other = {d: x.result()[1:] for d, x in other.items()}
        other_boards = {key: x.result()[1] for key, x in other_boards.items()}
    f = np.load(DEST/'line_fixture_diagnostic.npz')['f']
    i = np.argmin(abs(f-5.8))
    band = (f >= TARGET[0]-1e-6) & (f <= TARGET[1]+1e-6)
    arrays, summary = dict(f=f), dict(s21_reference=s21_reference(f, other[0][0]), launch={}, boards={})
    before = np.array([terms(q) for q in other[0][0]])
    arrays.update(uncorrected_S11=before[:, 0], uncorrected_S22=before[:, 1], uncorrected_t=before[:, 2])
    for name, p, rms in launches:
        q = np.array([terms(x) for x in p])
        h = np.exp(.5*(np.log(abs(q[:, 2]))+1j*np.unwrap(np.angle(q[:, 2]))))
        arrays.update({f'{name}_params': p, f'{name}_S11': q[:, 0], f'{name}_S22': q[:, 1],
                       f'{name}_S21': h, f'{name}_gamma': q[:, 3], f'{name}_rms': rms})
        summary['launch'][name] = dict(S11_dB=db(q[i, 0]), S22_dB=db(q[i, 1]), S21_dB=db(h[i]),
                                       S22_band_dB=[db(q[band, 1]).min(), db(q[band, 1]).max()],
                                       S11_deg=np.degrees(np.angle(q[i, 0])), S22_deg=np.degrees(np.angle(q[i, 1])),
                                       rms_5p8=rms[i], rms_median=np.median(rms))
    for board, n, b, rx, rms in boards:
        arrays.update({f'{board}_network': n, f'{board}_loadB': b, f'{board}_receiver': rx, f'{board}_rms': rms})
        row = dict(connector_D_5p8=directivity(n)[i].tolist(), loadB_5p8=[abs(b[i]), np.degrees(np.angle(b[i]))],
                   receiver_5p8=[abs(rx[i]), np.degrees(np.angle(rx[i]))], rms_5p8=rms[i], core={})
        for name, p, _ in launches:
            core = np.array([remove_fixture(a, c) for a, c in zip(n, p)])
            arrays[f'{board}_{name}_core'] = core
            D = directivity(core)
            row['core'][name] = dict(D_5p8=D[i].tolist(), D_band_min=D[band].min(axis=0).tolist(),
                                     D_band_median=np.median(D[band], axis=0).tolist(),
                                     S_P1_dB=db(core[i, :, 0]).tolist())
        ff, ratio, through = raw_ratio(board)
        k = np.argmin(abs(ff-5.8))
        row['raw_D_5p8'] = (-db(ratio[k])).tolist()
        parts = [split_leakage(ff, ratio[:, p], through[:, p]) for p in range(4)]
        row['split'] = [dict(constant=abs(x['constant']), constant_deg=np.degrees(np.angle(x['constant'])),
                             constant_D=-db(x['constant']), constant_range=x['constant_range'],
                             echo_5p8=abs(x['echo'][k]), rms=x['rms']) for x in parts]
        arrays.update({f'{board}_raw_ratio': ratio, 'f_raw': ff,
                       f'{board}_constant': np.array([x['constant'] for x in parts]),
                       f'{board}_echo': np.array([x['echo'] for x in parts]).T})
        summary['boards'][board] = row
    summary['s21_delay_test'] = delay_test(f, {**other, S21_DELAY_PS: launches[0][1:]},
                                           {**other_boards, **{(b[0], S21_DELAY_PS): b[1] for b in boards}})
    extra, summary['phase_test'] = phase_test(f, launches[0][1], {b[0]: b[1] for b in boards})
    arrays.update(extra)
    summary['launch_limit_5p8'] = launch_limit(f, launches[0][1], {b[0]: (b[2], b[3]) for b in boards})
    summary['load_check_receiver_minus_A_5p8'] = load_check(line_files())
    summary['excluded'] = 'H_Line40mm_direct_termA.s1p'
    sources = sorted(SOURCE.glob('*.s?p'))+[Path(__file__), DEST/'line_fixture_diagnostic.npz']
    summary['source_sha256'] = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    np.savez_compressed(DEST/'core_extraction.npz', **arrays)
    (DEST/'core_extraction.json').write_text(json.dumps(summary, indent=2, default=float)+'\n')
    print(json.dumps({k: v for k, v in summary.items() if k != 'source_sha256'}, default=lambda x: round(float(x), 3)))


if __name__ == '__main__':
    main()
