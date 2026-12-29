"""Final comparison of the comb coupler: simulation with rough copper, nickel and thin fingers against the boards. No EM solve.

Two reference planes:
* files:   the simulated coupler with the measured launches, feeds, loads and receiver around it, against the VNA files;
* coupler: the simulated coupler alone, against the measured core of coupler_core.
The simulation has five frequencies (half_wave.comb_sweep plus the 5.8 GHz runs); they are interpolated as complex numbers.
Run from Frontend/emerge: python -m reports.coupler_conclusion. It writes numbers and one plot, never a note.
"""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from .coupler_core import DEST, add_fixture, load_a, observe, read, s21_correction, terms
from .coupler_deembed import ROOT

RESULTS = ROOT/'Frontend/emerge/half_wave/results'
# four new frequencies, the 5.8 GHz run on the same mesh
CASES = {'smooth': 'comb_roughness/comb_smooth4.5_comb', 'rough': 'comb_roughness/comb_rough4.5_comb',
         'rough_75um': 'comb_etched/straight_comb', 'rough_65um': 'comb_etched/straight65_comb'}
INPUTS = ((0, 2, 3), (1, 3, 2), (2, 0, 1), (3, 1, 0))       # driven, coupled, isolated
TARGET = (5.725, 5.875)
F0 = 5.8


def db(x):
    return 20*np.log10(np.abs(x))


def simulated(case, f):
    """Interpolated 4-port at f (GHz) and the largest interpolation error at solved points that were left out."""
    a, b = np.load(RESULTS/f'comb_sweep/{case}.npz'), np.load(RESULTS/f'{CASES[case]}.npz')
    meta = [json.loads((RESULTS/f'{n}.json').read_text(encoding='utf-8')) for n in (f'comb_sweep/{case}', CASES[case])]
    assert meta[0]['mesh_sha256'] == meta[1]['mesh_sha256'], 'different meshes'
    fb = b['f']/1e9
    k = int(np.argmin(abs(fb-F0)))
    x = np.r_[a['f']/1e9, fb[k]]
    s = np.concatenate([a['Smat50'], b['Smat50'][k:k+1]])
    order = np.argsort(x)
    x, s = x[order], s[order]
    delay = -np.polyfit(2*np.pi*x, np.unwrap(np.angle(s[:, 1, 0])), 1)[0]
    flat = (s*np.exp(2j*np.pi*x*delay)[:, None, None]).reshape(len(x), -1)

    def at(g):
        g = np.atleast_1d(g)
        c = np.polynomial.polynomial.polyfit(x-F0, flat, len(x)-1)
        return np.polynomial.polynomial.polyval(g-F0, c).T.reshape(-1, 4, 4)*np.exp(-2j*np.pi*g*delay)[:, None, None]
    other = [i for i in range(len(fb)) if i != k]
    error = float(abs(at(fb[other])-b['Smat50'][other]).max()) if other else None
    return at(f), error


def in_files(core, z, board, configs, ga):
    """All 16 files of one board, S11 and S21 columns, as the VNA would record them (S21 delay corrected)."""
    out = []
    for i, c in enumerate(core):
        network = add_fixture(c, *terms(z['all_params'][i])[:4])
        out.append(observe(network, z[f'{board}_receiver'][i], configs, ga[i], z[f'{board}_loadB'][i]))
    return np.array(out)


def average(y, configs, src, rx):
    return y[:, [n for n, c in enumerate(configs) if c[0] == src and c[1] == rx], 1].mean(1)


def steps(f, sim, z, ga):
    """Every simulation against the files: both boards, all four inputs, averaged; even 10 MHz grid."""
    grid = [int(np.argmin(abs(f-v))) for v in np.arange(5.3, 6.3001, .01)]
    g = f[grid]
    band = (g >= TARGET[0]-1e-6) & (g <= TARGET[1]+1e-6)
    rms = lambda x: float(np.sqrt(np.mean(abs(x)**2)))
    rows = {c: [] for c in sim}
    measured_d = []
    for b in 'HV':
        ff, configs, y, _ = read(b)
        y = y[[int(np.argmin(abs(ff-v))) for v in g]]*np.stack([np.ones(len(g)), s21_correction(g, 23.5)], axis=-1)[:, None]
        files = {c: in_files(s, z, b, configs, ga)[grid] for c, s in sim.items()}
        for i, coupled, isolated in INPUTS:
            m31, m41 = average(y, configs, i, coupled), average(y, configs, i, isolated)
            measured_d.append((db(m31)-db(m41))[band].mean())
            for c, q in files.items():
                p31, p41 = average(q, configs, i, coupled), average(q, configs, i, isolated)
                rows[c].append(((db(p31)-db(p41))[band].mean(), rms(db(p31)-db(m31)), rms(db(p41)-db(m41)), rms((db(p41)-db(m41))[band]), rms(p41/p31-m41/m31)))
    names = ('file_D_band_dB', 'S31_rms_dB', 'S41_rms_dB', 'S41_rms_in_band_dB', 'ratio_rms')
    loss = lambda s: [float(db(s[grid, o, i]).mean()) for i, o in ((0, 1), (2, 3))]
    return dict({c: dict(zip(names, np.mean(v, 0).tolist()), through_dB=loss(sim[c])) for c, v in rows.items()},
                measured=dict(file_D_band_dB=float(np.mean(measured_d)), through_dB={b: loss(z[f'{b}_all_core']) for b in 'HV'}))


def main():
    z = np.load(DEST/'core_extraction.npz')
    f = z['f']
    k, band = int(np.argmin(abs(f-F0))), (f >= TARGET[0]-1e-6) & (f <= TARGET[1]+1e-6)
    fa, ga = load_a()
    ga = ga[[int(np.argmin(abs(fa-v))) for v in f]]
    sim, error = {}, {}
    for c in CASES:
        sim[c], error[c] = simulated(c, f)
    out = dict(interpolation_error=error, coupler={}, files={})
    curves = dict(coupler={}, files={})

    def row(coupled, isolated, through):
        d = db(coupled)-db(isolated)
        return dict(S21=db(through)[k], S31=db(coupled)[k], S41=db(isolated)[k], D=d[k], S31_mean=db(coupled).mean(), S41_mean=db(isolated).mean(),
                    S21_mean=db(through).mean(), D_band=[d[band].min(), d[band].max()], D_mean=d.mean())
    for name, s in {**sim, **{f'measured_{b}': z[f'{b}_all_core'] for b in 'HV'}}.items():
        curves['coupler'][name] = (s[:, 2, 0], s[:, 3, 0], s[:, 1, 0])
        out['coupler'][name] = row(*curves['coupler'][name])
        out['coupler'][name]['D_all_inputs'] = [float((db(s[:, c, i])-db(s[:, o, i]))[k]) for i, c, o in INPUTS]
    for b in 'HV':
        ff, configs, y, _ = read(b)
        idx = [int(np.argmin(abs(ff-v))) for v in f]
        y = y[idx]*np.stack([np.ones(len(f)), s21_correction(f, 23.5)], axis=-1)[:, None]
        for name, data in {**{c: in_files(s, z, b, configs, ga) for c, s in sim.items()},
                           'fit': in_files(z[f'{b}_all_core'], z, b, configs, ga), 'measured': y}.items():
            get = lambda rx: average(data, configs, 0, rx)
            curves['files'][b, name] = (get(2), get(3), get(1))
            out['files'][f'{b} {name}'] = row(*curves['files'][b, name])
        for c in CASES:                                   # distance to the files, all three transmissions
            out['files'][f'{b} {c}']['rms_to_files'] = {n: float(np.sqrt(np.mean(abs(p-q)**2))) for n, p, q in
                                                        zip(('S31', 'S41', 'S21'), curves['files'][b, c], curves['files'][b, 'measured'])}
    out['steps'] = steps(f, sim, z, ga)
    (DEST/'conclusion.json').write_text(json.dumps(out, indent=1, default=float)+'\n', encoding='utf-8')
    r = lambda v: {a: (np.round(b, 2).tolist() if not isinstance(b, dict) else {p: round(q, 4) for p, q in b.items()}) for a, b in v.items()}
    print('interpolation error', error)
    print(json.dumps(out['steps'], indent=1, default=lambda v: round(float(v), 3)))
    for part in ('coupler', 'files'):
        for n, v in out[part].items():
            print(part, n, r(v))
    figure(f, curves)


def figure(f, curves):
    blue, orange, grey = '#257de0', '#f47230', '#777777'
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.6), sharey=True)
    panels = ((axes[0], lambda c: curves['files']['H', c], lambda b: curves['files'][b, 'measured'], 'As the VNA shows it, launches included'),
              (axes[1], lambda c: curves['coupler'][c], lambda b: curves['coupler'][f'measured_{b}'], 'The coupler alone, launches removed'))
    for ax, model, board, title in panels:
        for j in (0, 1):
            label = lambda text: text if j == 0 else None
            for b, look, name in (('H', '-', 'horizontal'), ('V', '--', 'vertical')):
                ax.plot(f, db(board(b)[j]), color=orange, lw=2, ls=look, label=label(f'Measured, {name} board'))
            ax.fill_between(f, db(model('rough_65um')[j]), db(model('rough_75um')[j]), color=blue, alpha=.25, lw=0, label=label('Same, fingers between 65 and 75 µm'))
            ax.plot(f, db(model('rough_65um')[j]), color=blue, lw=2, label=label('Simulated: rough copper, nickel, 65 µm fingers'))
            ax.plot(f, db(model('smooth')[j]), color=grey, lw=1.6, ls=':', label=label('Simulated: as drawn, smooth copper'))
        ax.set_title(title, loc='left', fontsize=11.5)
        ax.text(5.32, -13.2, 'S31, coupled', fontsize=10.5)
        ax.text(5.32, -27.2, 'S41, isolated', fontsize=10.5)
    for q in axes:
        q.axvspan(*TARGET, color='#eeeeee', zorder=0)
        q.set(xlim=(5.3, 6.3), xlabel='Frequency, GHz')
        q.grid(axis='y', color='#e5e5e5', lw=.8)
        q.spines[['top', 'right']].set_visible(False)
    axes[0].set(ylabel='dB', ylim=(-55, -10))
    fig.legend(*axes[0].get_legend_handles_labels(), loc='lower center', ncol=3, frameon=False, fontsize=10.5)
    fig.tight_layout(rect=(0, .1, 1, 1))
    fig.savefig(DEST/'conclusion.png', dpi=140, facecolor='white', bbox_inches='tight')


if __name__ == '__main__':
    main()
