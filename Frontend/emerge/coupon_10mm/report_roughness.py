"""Figures and numbers for Coupon report 14: copper roughness and nickel versus a higher Dk.

Run from Frontend/emerge: python -m coupon_10mm.report_roughness. No EM solve; it does not write the note.
The EMerge cases come from coupon_10mm.roughness_line with lengths 2 and 5.
"""
import json
import numpy as np
from scipy.optimize import least_squares
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle
from .report_paths import HERE, REPORTS
from simulation.coupled_2d import single
from .roughness import COPPER, MU0, nickel_on_copper, normalised, skin_depth

OUT = REPORTS/'assets/roughness'
C0 = 299792458.
F0 = 5.8e9
DB_CM = 20/np.log(10)/100                     # 1/m to dB/cm
MEASURED = dict(eps_eff=3.46, loss=(.33, .36))  # 90/10 mm lines and launch fit, reports 12 and 13
BLUE, ORANGE, GREY = '#0072b2', '#d55e00', '#555555'


def cascade(s):
    s11, s12, s21, s22 = s[0][0], s[0][1], s[1][0], s[1][1]
    return np.array([[-(s11*s22-s12*s21), s11], [-s22, 1]])/s21


def emerge_lines(short=2, long=5):
    """eps_eff and loss at 5.8 GHz from two line lengths; the ports drop out."""
    a, b = [json.loads((HERE/f'result_roughness_line_{n}mm.json').read_text(encoding='utf-8')) for n in (short, long)]
    out = {}
    for name in a:
        if name in b:
            sa, sb = [np.array(r[name]['S'])[0]@[1, 1j] for r in (a, b)]
            g = [np.log(w) for w in np.linalg.eigvals(cascade(sb)@np.linalg.inv(cascade(sa)))]
            g = np.mean([x if x.imag > 0 else -x for x in g])/(long-short)*1e3
            out[name] = dict(eps_eff=float((g.imag*C0/(2*np.pi*F0))**2), loss_dB_cm=float(abs(g.real)*DB_CM))
    return out


# Wideband line model. Extra inductance and resistance of each face = its share (1/m) times its surface impedance.
SHARE = dict(under=2870., ground=2480., top=3000.)      # set so that the EMerge cases at 5.8 GHz are reproduced
L_OUT = 49.5*np.sqrt(3.28)/C0                           # H/m without the field inside the copper


def surface(f, rq):
    grid = np.linspace(0, 8, 161)
    table = np.array([normalised(round(float(g), 6)) for g in grid])
    d = skin_depth(f)
    return (np.interp(rq/d, grid, table.real)+1j*np.interp(rq/d, grid, table.imag))/(COPPER*d)


def line(f, dk, tand, rq, nickel=True):
    """Propagation constant and impedance; dk at 5.8 GHz, falling slowly with frequency as tand requires."""
    er = dk*(1-1.466*tand*np.log10(f/F0))
    e0 = 3.249+.646*(er-4.5)+.029*(f/F0)**1.5
    top = np.array([nickel_on_copper(x) for x in f]) if nickel else surface(f, 0)
    w = 2*np.pi*f
    z = 1j*w*L_OUT+L_OUT/MU0*(SHARE['under']*surface(f, rq)+SHARE['ground']*surface(f, min(rq, .6e-6))+SHARE['top']*top)
    y = 1j*w*e0/(C0**2*L_OUT)*(1-1j*tand*er*(e0-1)/(e0*(er-1)))
    g = np.sqrt(z*y)
    return g, np.sqrt(z/y)


def imitate(f, rq, dk=4.5, tand=.018, length=.08, nickel=True):
    """Fit smooth copper, with or without nickel, to a rough line with nickel over 80 mm.

    What is left is all a sweep could use."""
    target, z_rough = line(f, dk, tand, rq)
    def left(p):
        return (line(f, *p, 0, nickel)[0]-target)*length
    fit = least_squares(lambda p: np.r_[left(p).real*8.686/.05, np.degrees(left(p).imag)/.5], [4.7, .02])
    rest = left(fit.x)
    k = np.argmin(abs(f-F0))
    return dict(Rq_um=rq*1e6, true=[dk, tand], copy=[float(v) for v in fit.x],
                left_dB=float(abs(rest.real).max()*8.686), left_deg=float(np.degrees(abs(rest.imag).max())),
                Z0_rough=float(z_rough.real[k]), Z0_copy=float(line(f, *fit.x, 0, nickel)[1].real[k]))


def layers_figure():
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.add_patch(Rectangle((0, 0), 10, 2.2, color='#e6e3c8'))
    ax.add_patch(Rectangle((0, -.55), 10, .55, color='#c77b45'))
    ax.add_patch(Rectangle((2.72, 2.2), 4.56, 1.56, color='#e8b923'))
    ax.add_patch(Rectangle((2.8, 2.2), 4.4, 1.48, color='#9aa3ab'))
    x = np.linspace(3.05, 6.95, 79)
    teeth = 2.2-.17*(np.arange(79) % 2)*(.6+.4*np.sin(np.arange(79)*1.7))
    ax.add_patch(Polygon(np.r_[np.c_[x, teeth], [[6.95, 3.43], [3.05, 3.43]]], color='#c77b45'))
    ax.text(5, 2.85, 'Copper track\n0.37 mm × 35 µm', ha='center', va='center', fontsize=11)
    ax.text(5, 1.0, 'FR4 (7628): 0.21 mm, Dk 4.5, loss tangent 0.02', ha='center', fontsize=11)
    ax.text(5, -.4, 'L2 ground, copper', ha='center', fontsize=11)
    note = dict(fontsize=10.5, va='center', arrowprops=dict(arrowstyle='-', color=GREY, lw=1))
    ax.annotate('Nickel, 4 µm\nonly on top and sides', (7.08, 3.1), (7.75, 3.0), **note)
    ax.annotate('Gold, 0.05 µm\nnot in the model', (7.24, 3.65), (7.75, 3.85), **note)
    ax.annotate('Rough underside,\nno nickel: Rq 2.8 µm', (3.2, 2.12), (.15, 2.75), **note)
    ax.annotate('Top of L2: Rq 0.6 µm', (1.6, 0), (.15, .5), **note)
    ax.set(xlim=(0, 10), ylim=(-.6, 4.3))
    ax.set_title('Assumed cross-section (nickel, gold and roughness drawn much too large)', fontsize=12)
    ax.axis('off')
    fig.tight_layout()
    fig.savefig(OUT/'track_layers.png', dpi=150, facecolor='white')
    plt.close(fig)


def copy_figure(f, case):
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.5, 4))
    rq = case['Rq_um']*1e-6
    rough, copy = line(f, *case['true'], rq)[0], line(f, *case['copy'], 0)[0]
    names = (f"Rough copper, Dk {case['true'][0]:.2f}, loss tangent {case['true'][1]:.3f}",
             f"Smooth copper, Dk {case['copy'][0]:.2f}, loss tangent {case['copy'][1]:.3f}")
    for g, color, name, look in ((rough, BLUE, names[0], dict(lw=5, alpha=.45)), (copy, ORANGE, names[1], dict(lw=1.8, ls='--'))):
        a.plot(f/1e9, g.real*DB_CM*8, color=color, label=name, **look)
        b.plot(f/1e9, (g.imag*C0/(2*np.pi*f))**2, color=color, label=name, **look)
    a.set(title='Loss of 80 mm track, dB', xlabel='Frequency (GHz)', ylim=(0, None))
    b.set(title='εeff (sets the delay)', xlabel='Frequency (GHz)')
    for ax in (a, b):
        ax.set_xlim(0, 6.3)
        ax.grid(alpha=.25)
        ax.spines[['top', 'right']].set_visible(False)
    b.legend(fontsize=9, loc='upper right', frameon=False)
    fig.tight_layout()
    fig.savefig(OUT/'roughness_copy.png', dpi=150, facecolor='white')
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cases = emerge_lines()
    per_dk = (cases['smooth 4.8']['eps_eff']-cases['smooth 4.4']['eps_eff'])/.4
    looks = lambda e: 4.5+(e-cases['smooth 4.5']['eps_eff'])/per_dk
    for c in cases.values():
        c['looks_like_Dk'] = looks(c['eps_eff'])
    one = np.array([F0])
    check = {}
    for name, args in {'smooth 4.5': (4.5, .02, 0, False), 'foil 2.8/0.6': (4.5, .02, 2.8e-6, False),
                       'smooth ENIG': (4.5, .02, 0, True), 'foil 2.8/0.6 ENIG': (4.5, .02, 2.8e-6, True)}.items():
        g = line(one, *args)[0][0]
        check[name] = dict(eps_eff=float((g.imag*C0/(2*np.pi*F0))**2), loss_dB_cm=float(g.real*DB_CM))
    # loss tangent needed for the measured loss; the dielectric part grows in proportion to it
    k0 = line(one, 4.5, .02, 0)[0][0].real-line(one, 4.5, .0, 0)[0][0].real
    need = {n: [.02+.02*(m-cases[n]['loss_dB_cm'])/(k0*DB_CM) for m in MEASURED['loss']] for n in ('smooth ENIG', 'foil 2.8/0.6 ENIG')}
    f = np.linspace(.1, 6.3, 63)*1e9
    copies = [imitate(f, rq) for rq in (2e-6, 2.8e-6)]
    plain = [imitate(f, rq, nickel=False) for rq in (2e-6, 2.8e-6)]      # the usual model: smooth copper only
    height = {str(h): float(single(370., t_um=30., er=4.5, h_um=h, d_um=10., lid_um=1500, xpad_um=1500)[0]) for h in (190, 210, 230)}
    metrics = dict(measured=MEASURED, measured_looks_like_Dk=looks(MEASURED['eps_eff']), eps_eff_per_Dk=per_dk,
                   emerge_5p8GHz=cases, line_model_check=check, loss_tangent_needed=need, smooth_copy_0p1_to_6p3GHz=copies,
                   plain_copper_copy_0p1_to_6p3GHz=plain, Z0_for_board_height_um=height)
    (OUT/'metrics.json').write_text(json.dumps(metrics, indent=1, ensure_ascii=False)+'\n', encoding='utf-8')
    layers_figure()
    copy_figure(f, copies[1])
    print(json.dumps(metrics, indent=1))


if __name__ == '__main__':
    main()
