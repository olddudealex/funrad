"""Numbers and plots for the short half-wave coupler note. No EM solve; it never edits a note.

Half-wave runs: half_wave.plain (results/plain). Comb runs: half_wave.comb_sweep, comb_etched and comb_roughness.
Both couplers: same solver, no lid, Dk 4.5, rough copper with nickel unless a case says otherwise.
Half-wave: P4 coupled, P3 isolated. Comb: P3 coupled, P4 isolated.
Run from Frontend/emerge: python -m reports.half_wave_report
"""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import CubicSpline
from .coupler_core import add_fixture
from .coupler_deembed import ROOT
from .coupler_tape import measured

RESULTS = ROOT/'Frontend/emerge/half_wave/results'
DEST = ROOT/'Notes/FunRad/Frontend/Coupler/assets/half_wave_short'
BLUE, ORANGE, GREY, COPPER = '#257de0', '#f47230', '#777777', '#c98a4b'
BAND = np.linspace(5.725, 5.875, 31)
WIDE = np.linspace(5.3, 6.3, 201)
F0 = 5.8
# files that belong to one geometry on one mesh
HALF = {'rough': ['plain/g43_L136', 'plain/g43_wide'], 'er43': ['plain/g43_er43'], 'er47': ['plain/g43_er47'], 'etch25': ['plain/g43_etch25', 'plain/g43_etch25_wide'],
        'etch35': ['plain/g43_etch35'], 'fine': ['plain/g43_fine'], 'gap60': ['plain/dec_rough', 'plain/dec_rough_wide'], 'gap60_etch25': ['plain/dec_rough_etch12', 'plain/dec_etch12_wide']}
COMB = {'smooth': ['comb_roughness/comb_smooth4.5_comb', 'comb_sweep/smooth'], 'rough': ['comb_roughness/comb_rough4.5_comb', 'comb_sweep/rough'],
        'er43': ['plain/comb_er4.3'], 'er47': ['plain/comb_er4.7'], 'etch25': ['comb_etched/straight_comb', 'comb_sweep/rough_75um'],
        'etch35': ['comb_etched/straight65_comb', 'comb_sweep/rough_65um']}
ROLES = dict(half=(3, 2), comb=(2, 3))            # coupled, isolated row


def db(x):
    return 20*np.log10(np.abs(x))


def solved(files):
    f, s = [], []
    for name in files:
        z = np.load(RESULTS/f'{name}.npz')
        f.append(z['f']/1e9)
        s.append(z['Smat50'])
    f, s = np.concatenate(f), np.concatenate(s)
    order = np.argsort(f)
    return f[order], s[order]


def interpolate(f, s, g):
    """Complex interpolation after taking out the through delay."""
    delay = -np.polyfit(2*np.pi*f, np.unwrap(np.angle(s[:, 1, 0])), 1)[0]
    turn = lambda x, sign: np.exp(sign*2j*np.pi*x*delay)[:, None, None]
    flat = s*turn(f, 1)
    if len(f) < 4:
        c = np.polynomial.polynomial.polyfit(f-F0, flat.reshape(len(f), -1), len(f)-1)
        out = np.polynomial.polynomial.polyval(g-F0, c).T.reshape(-1, 4, 4)
    else:
        out = CubicSpline(f, flat)(g)
    return out*turn(g, -1)


def summary(kind, files):
    f, s = solved(files)
    c, o = ROLES[kind]
    at = interpolate(f, s, np.array([F0]))[0]
    band = interpolate(f, s, BAND)
    d = db(band[:, c, 0])-db(band[:, o, 0])
    return dict(coupling_dB=db(at[c, 0]), isolation_dB=db(at[o, 0]), D_dB=db(at[c, 0])-db(at[o, 0]), D_band_dB=[d.min(), d.max()],
                through_dB=db(at[1, 0]), S11_dB=db(at[0, 0]), solved_GHz=f.tolist())


def loaded(s, kind, gammas):
    """Directivity seen when ports 2, 3 and 4 end in the reflections gammas (n, 3)."""
    c, o = ROLES[kind]
    a = np.zeros((len(gammas), 4), complex)
    g = np.concatenate([np.zeros((len(gammas), 1)), gammas], 1)
    e = np.array([1, 0, 0, 0], complex)
    a = np.linalg.solve(np.eye(4)-g[:, :, None]*s, np.broadcast_to(e, (len(g), 4))[..., None])[..., 0]
    b = a@s.T
    return db(b[:, c])-db(b[:, o])


def matching(s, kind, sizes, n=20000):
    phase = np.exp(2j*np.pi*np.random.default_rng(1).random((n, 3)))
    return np.array([np.percentile(loaded(s, kind, r*phase), (5, 50, 95)) for r in sizes])


def on_our_boards(s, kind):
    """The same launches and feeds as on the measured coupons, perfect loads: directivity for each input."""
    launch = measured()['H']['launch']
    n = add_fixture(s, *launch)
    partner = {'half': ((0, 3, 2), (1, 2, 3), (2, 1, 0), (3, 0, 1)), 'comb': ((0, 2, 3), (1, 3, 2), (2, 0, 1), (3, 1, 0))}[kind]
    return [float(db(n[c, i])-db(n[o, i])) for i, c, o in partner]


def layouts():
    fig, axes = plt.subplots(2, 1, figsize=(11.5, 5.4), gridspec_kw=dict(height_ratios=(1.45, 1), hspace=.12))
    ref = json.loads((RESULTS/'plain/outline_g43_L136.json').read_text())
    comb = json.loads((ROOT/'Frontend/emerge/results_redesign/final51_copper9_e61849bc8c/layout.json').read_text())
    for ax, polygons, total, y, title, names in (
            (axes[0], ref['polygons'], ref['total_length'], 3, 'Half-wave coupler', ('P1 input', 'P2 through', 'P3 isolated', 'P4 coupled')),
            (axes[1], comb['polygons'], comb['info']['total_x'], 1.25, 'Original quarter-wave coupler with combs', ('P1 input', 'P2 through', 'P3 coupled', 'P4 isolated'))):
        shift = -total/2
        for p in polygons:
            q = np.array(p)
            ax.fill(q[:, 0]+shift, q[:, 1], color=COPPER, lw=0)
        for (px, py), name in zip(((shift, y), (-shift, y), (shift, -y), (-shift, -y)), names):
            ax.text(px+(-.3 if px < 0 else .3), py, name, ha='right' if px < 0 else 'left', va='center', fontsize=10.5)
        ax.set(aspect='equal', xlim=(-15.6, 15.6))
        ax.set_title(title, loc='left', fontsize=12)
        ax.axis('off')
    a = axes[0]
    arrow = lambda ax, p, q: ax.annotate('', p, q, arrowprops=dict(arrowstyle='<->', color='#333333', lw=1.1, shrinkA=0, shrinkB=0))
    arrow(a, (-6.8, 1.05), (6.8, 1.05))
    a.text(0, 1.2, '13.6 mm side by side', ha='center', va='bottom', fontsize=10.5)
    a.text(0, -.9, 'tracks 0.37 mm wide, gap 0.43 mm', ha='center', va='top', fontsize=10.5)
    a.set_ylim(-3.6, 3.6)
    b = axes[1]
    arrow(b, (-2.55, 1.0), (2.55, 1.0))
    b.text(0, 1.15, '5.1 mm side by side', ha='center', va='bottom', fontsize=10.5)
    b.text(0, -1.35, 'tracks 0.37 mm wide, gap 0.13 mm,\ncomb fingers 0.10 mm', ha='center', va='top', fontsize=10.5)
    b.set_ylim(-2.7, 2.2)
    fig.savefig(DEST/'layout.png', dpi=140, facecolor='white', bbox_inches='tight')


def style(ax, xlabel='Frequency, GHz'):
    ax.grid(axis='y', color='#e5e5e5', lw=.8)
    ax.spines[['top', 'right']].set_visible(False)
    ax.set_xlabel(xlabel)


def results_plot():
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.5, 5.2))
    looks = {'rough': (BLUE, '-', 'Chosen: gap 0.43 mm, length 13.6 mm'), 'gap60': (GREY, ':', 'Earlier version, gap 0.60 mm'),
             'etch25': (ORANGE, '-', 'Chosen, tracks 25 µm narrower'), 'etch35': (ORANGE, '--', 'Chosen, tracks 35 µm narrower')}
    for case, (color, look, label) in looks.items():
        f, s = solved(HALF[case])
        g = WIDE[(WIDE >= f.min()-1e-9) & (WIDE <= f.max()+1e-9)]
        z = interpolate(f, s, g)
        ax.plot(g, db(z[:, 3, 0]), color=color, ls=look, lw=2, label=label)
        ax.plot(g, db(z[:, 2, 0]), color=color, ls=look, lw=2)
        bx.plot(g, db(z[:, 3, 0])-db(z[:, 2, 0]), color=color, ls=look, lw=2)
        bx.plot(f, db(s[:, 3, 0])-db(s[:, 2, 0]), 'o', color=color, ms=4.5)
    f, s = solved(HALF['rough'])
    ax.plot(WIDE, db(interpolate(f, s, WIDE)[:, 0, 0]), color=BLUE, lw=1, alpha=.6)
    ax.plot(WIDE, db(interpolate(f, s, WIDE)[:, 1, 0]), color=BLUE, lw=1, alpha=.6)
    ax.set(ylabel='dB', ylim=(-72, 2), xlim=(5.3, 6.3))
    bx.set(ylabel='Directivity, dB', ylim=(0, 45), xlim=(5.3, 6.3))
    ax.set_title('S-parameters, input P1', loc='left', fontsize=11.5)
    bx.set_title('Directivity, S41 − S31', loc='left', fontsize=11.5)
    for q in (ax, bx):
        q.axvspan(BAND[0], BAND[-1], color='#eeeeee', zorder=0)
        style(q)
    ax.text(5.32, -4.5, 'S21, through', fontsize=10)
    ax.text(5.32, -18.5, 'S41, coupled', fontsize=10)
    ax.text(5.32, -53, 'S11, reflection (thin)', fontsize=10)
    ax.text(5.32, -34, 'S31, isolated', fontsize=10)
    fig.legend(*ax.get_legend_handles_labels(), loc='lower center', ncol=4, frameon=False, fontsize=10.5)
    fig.tight_layout(rect=(0, .07, 1, 1))
    fig.savefig(DEST/'results.png', dpi=140, facecolor='white', bbox_inches='tight')


def comparison_plot():
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    for files, color, kind, name in ((HALF, BLUE, 'half', 'Half-wave'), (COMB, ORANGE, 'comb', 'Comb')):
        c, o = ROLES[kind]
        for case, look, label in (('rough', '-', 'as drawn'), ('etch25', '--', 'copper 25 µm narrower')):
            z = interpolate(*solved(files[case]), WIDE)
            ax.plot(WIDE, db(z[:, c, 0])-db(z[:, o, 0]), color=color, ls=look, lw=2, label=f'{name}, {label}')
    ax.axvspan(BAND[0], BAND[-1], color='#eeeeee', zorder=0)
    ax.set(ylabel='Directivity, dB', ylim=(0, 52), xlim=(5.3, 6.3))
    style(ax)
    ax.legend(frameon=False, fontsize=10.5, ncol=2, loc='upper left')
    fig.tight_layout()
    fig.savefig(DEST/'comparison.png', dpi=140, facecolor='white', bbox_inches='tight')


def sensitivity_plot(out):
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.5, 5.0), gridspec_kw=dict(width_ratios=(1.15, 1)))
    rows = [('rough', 'As drawn, Dk 4.5'), ('er43', 'Dk 4.3'), ('er47', 'Dk 4.7'), ('etch25', 'Copper 25 µm narrower'), ('etch35', 'Copper 35 µm narrower')]
    for i, (case, _) in enumerate(rows):
        for kind, color, shift in (('half', BLUE, -.14), ('comb', ORANGE, .14)):
            lo, hi = out[kind][case]['D_band_dB']
            ax.plot((lo, hi), (i+shift, i+shift), color=color, lw=6, solid_capstyle='round', label={'half': 'Half-wave', 'comb': 'Comb'}[kind] if i == 0 else None)
    ax.set_yticks(range(len(rows)), [r[1] for r in rows], fontsize=10.5)
    ax.invert_yaxis()
    ax.set(xlim=(0, 45))
    style(ax, 'Directivity across 5.725–5.875 GHz, dB')
    ax.grid(axis='x', color='#e5e5e5', lw=.8)
    ax.grid(axis='y', visible=False)
    ax.legend(frameon=False, fontsize=10.5, loc='lower left')
    ax.set_title('Material and etching', loc='left', fontsize=11.5)
    m = out['matching']
    x = m['return_loss_dB']
    for kind, color, look in (('half', BLUE, '-'), ('comb', ORANGE, '--')):
        q = np.array(m[kind])
        bx.fill_between(x, q[:, 0], q[:, 2], color=color, alpha=.15, lw=0)
        bx.plot(x, q[:, 1], color=color, ls=look, lw=2, label={'half': 'Half-wave', 'comb': 'Comb'}[kind])
    bx.set(xlim=(max(x), min(x)), ylim=(0, 45), ylabel='Directivity seen, dB')
    style(bx, 'Return loss of whatever ends P2, P3 and P4, dB')
    bx.legend(frameon=False, fontsize=10.5)
    bx.set_title('Bad matching', loc='left', fontsize=11.5)
    fig.tight_layout()
    fig.savefig(DEST/'sensitivity.png', dpi=140, facecolor='white', bbox_inches='tight')


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    out = {kind: {c: summary(kind, f) for c, f in files.items() if all((RESULTS/f'{n}.npz').exists() for n in f)} for kind, files in (('half', HALF), ('comb', COMB))}
    loss = np.arange(8., 40.1, 1.)
    s = {kind: interpolate(*solved(files['rough']), np.array([F0]))[0] for kind, files in (('half', HALF), ('comb', COMB))}
    out['matching'] = dict(return_loss_dB=loss.tolist(), note='5, 50 and 95 percent of random phases', **{k: matching(v, k, 10**(-loss/20)).tolist() for k, v in s.items()})
    out['on_our_boards_D_dB'] = {k: {c: on_our_boards(interpolate(*solved(files[c]), np.array([F0]))[0], k) for c in ('rough', 'etch25')} for k, files in (('half', HALF), ('comb', COMB))}
    out['interpolation_error'] = 0.              # three solved points, as in the search, must predict the two band edges
    for case in ('gap60', 'gap60_etch25'):
        f, z = solved(HALF[case])
        pick = lambda values: [int(np.argmin(abs(f-v))) for v in values]
        keep, test = pick((5.55, 5.8, 6.05)), pick((5.725, 5.875))
        out['interpolation_error'] = max(out['interpolation_error'], float(abs(interpolate(f[keep], z[keep], f[test])-z[test]).max()))
    (DEST/'metrics.json').write_text(json.dumps(out, indent=1, default=float)+'\n', encoding='utf-8')
    for kind in ('half', 'comb'):
        for c, v in out[kind].items():
            print(kind, c, {k: np.round(x, 2).tolist() for k, x in v.items() if k != 'solved_GHz'})
    for i in (2, 7, 12, 22):
        print('return loss', loss[i], 'half', np.round(out['matching']['half'][i], 1), 'comb', np.round(out['matching']['comb'][i], 1))
    print('on our boards', {k: {c: np.round(x, 1).tolist() for c, x in v.items()} for k, v in out['on_our_boards_D_dB'].items()}, 'interpolation', out['interpolation_error'])
    layouts()
    results_plot()
    comparison_plot()
    sensitivity_plot(out)


if __name__ == '__main__':
    main()
