"""Schematic of the de-embedding set-up: what is measured and what is removed.

Writes assets/deembedding/setup_diagram.png next to the de-embedding note.
Run from Frontend/emerge: python -m reports.coupler_deembed_diagram
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

from reports.coupler_deembed import OUT, LINES, FEED

LAUNCH = '#f2a65a'   # unknown error box, removed
TRACK = '#8c8c8c'    # known-length track
CORE = '#5b8fd1'     # what we want
VNA = '#e6e6e6'
PLANE = '#c0392b'


def box(ax, x0, y0, w, h, fc, text, fs=9, ec='black', bold=False):
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle='round,pad=0.02,rounding_size=0.4',
                                fc=fc, ec=ec, lw=1.2))
    ax.text(x0+w/2, y0+h/2, text, ha='center', va='center', fontsize=fs,
            weight='bold' if bold else 'normal')


def track(ax, x0, x1, y, label=None, dy=0.55):
    ax.plot([x0, x1], [y, y], color=TRACK, lw=5, solid_capstyle='butt', zorder=1)
    if label:
        ax.text((x0+x1)/2, y+dy, label, ha='center', va='bottom', fontsize=8.5)


def plane(ax, x, y0, y1, label=None, color=PLANE, ls='--', top=True):
    ax.plot([x, x], [y0, y1], color=color, ls=ls, lw=1.3, zorder=3)
    if label:
        ax.text(x, y1+0.15 if top else y0-0.15, label, ha='center',
                va='bottom' if top else 'top', fontsize=7.5, color=color)


def brace(ax, x0, x1, y, text, color):
    ax.annotate('', xy=(x0, y), xytext=(x1, y),
                arrowprops=dict(arrowstyle='|-|', color=color, lw=1.2, shrinkA=0, shrinkB=0))
    ax.text((x0+x1)/2, y-0.25, text, ha='center', va='top', fontsize=8, color=color)


def arrow(ax, x0, y0, x1, y1, text=None, tx=0, ty=0, color='black'):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle='-|>', mutation_scale=10,
                                 color=color, lw=1))
    if text:
        ax.text(x1+tx, y1+ty, text, fontsize=8.5, color=color, ha='center', va='center')


def line_coupon(ax):
    ax.set_title('(a) Calibration structure: line coupon, measured three times '
                 '(10 / 40 / 90 mm)', loc='left', fontsize=10.5, weight='bold')
    y = 5
    box(ax, 0, y-1.3, 8, 2.6, VNA, 'VNA\nport 1\n(source)')
    box(ax, 92, y-1.3, 8, 2.6, VNA, 'VNA\nport 2\n(receiver,\nreflects $\\Gamma_r$)', fs=8)
    track(ax, 8, 10, y)
    track(ax, 90, 92, y)
    box(ax, 10, y-1.5, 12, 3, LAUNCH, 'launch A\nSMA + pad\ntransition')
    box(ax, 78, y-1.5, 12, 3, LAUNCH, 'launch B\n(mirror of A)')
    lens = ' / '.join(f'{v*1e3:.1f}' for v in LINES.values())
    track(ax, 22, 78, y, f'microstrip track, pad centre to pad centre: {lens} mm\n'
                         'no reflections (reference = track $Z_c$), only $x=e^{-\\gamma\\ell}$')
    plane(ax, 10, y-2.2, y+2.4, 'VNA calibration\nplane')
    plane(ax, 90, y-2.2, y+2.4, 'VNA calibration\nplane')
    plane(ax, 22, y-2.2, y+2.4, 'pad\ncentre', color='black', ls=':')
    plane(ax, 78, y-2.2, y+2.4, 'pad\ncentre', color='black', ls=':')
    # error-box terms on launch A
    arrow(ax, 11.5, y+2.0, 8.8, y+2.0, '$e_{00}$', tx=-1.3, ty=0.15)
    arrow(ax, 20.5, y+2.0, 23.2, y+2.0, '$e_{11}$', tx=1.3, ty=0.15)
    ax.text(16, y-1.95, '$t=e_{10}^2$ through', ha='center', va='top', fontsize=8.5)
    brace(ax, 10, 22, y-3.0, 'error box E (unknown)', '#b5651d')
    brace(ax, 78, 90, y-3.0, 'same error box E', '#b5651d')
    brace(ax, 22, 78, y-3.0, 'known length; $\\gamma$ (loss, $\\varepsilon_{eff}$) fitted', '#555555')
    ax.text(50, y-4.6, 'Measured per coupon: S11 with port 2 on VNA, S21, and S11 with port 2 on a '
            'matched load.   Fitted: $e_{00}, e_{11}, t, \\gamma, \\Gamma_r$.',
            ha='center', va='top', fontsize=8.5, style='italic')
    ax.set_xlim(-1, 101)
    ax.set_ylim(-0.3, 9.6)


def coupler_coupon(ax):
    ax.set_title('(b) Device: coupler coupon. Every port has the same launch, '
                 f'plus a {FEED*1e3:.3f} mm feed', loc='left', fontsize=10.5, weight='bold')
    yt, yb = 7.0, 3.4
    box(ax, 41, yb-1.2, 18, yt-yb+2.4, CORE, 'coupler core\n$\\mathbf{S}_{core}$\n(what we want)',
        fs=9.5, bold=True)
    ports = [('P1 input\nVNA port 1', yt, 'L'), ('P3 coupled\nVNA 2 or load', yb, 'L'),
             ('P2 through\nVNA 2 or load', yt, 'R'), ('P4 isolated\nVNA 2 or load', yb, 'R')]
    for name, y, side in ports:
        if side == 'L':
            box(ax, 0, y-0.8, 8, 1.6, VNA, name, fs=8)
            track(ax, 8, 10, y)
            box(ax, 10, y-0.9, 8, 1.8, LAUNCH, 'launch', fs=8.5)
            track(ax, 18, 41, y, 'feed (same track, $\\gamma$)' if y == yt else None, dy=0.35)
            plane(ax, 10, y-1.1, y+1.1, 'VNA calibration\nplane' if y == yt else None)
            plane(ax, 41, y-1.1, y+1.1, color='black', ls=':')
        else:
            box(ax, 92, y-0.8, 8, 1.6, VNA, name, fs=8)
            track(ax, 90, 92, y)
            box(ax, 82, y-0.9, 8, 1.8, LAUNCH, 'launch', fs=8.5)
            track(ax, 59, 82, y, 'feed (same track, $\\gamma$)' if y == yt else None, dy=0.35)
            plane(ax, 90, y-1.1, y+1.1)
            plane(ax, 59, y-1.1, y+1.1, color='black', ls=':')
    ax.text(41, yb-1.6, 'core\nplane', ha='center', va='top', fontsize=7.5)
    ax.text(59, yb-1.6, 'core\nplane', ha='center', va='top', fontsize=7.5)
    brace(ax, 10, 41, 0.9, 'fixture = launch E + feed  (removed)', '#b5651d')
    brace(ax, 59, 90, 0.9, 'fixture = launch E + feed  (removed)', '#b5651d')
    ax.text(50, -0.75, 'Ports not on the VNA are closed with the external loads a/b/c; '
            'the port being received sees $\\Gamma_r$.', ha='center', va='top', fontsize=8.5,
            style='italic')
    ax.set_xlim(-1, 101)
    ax.set_ylim(-1.8, 9.6)


def steps(ax):
    ax.set_title('(c) Procedure', loc='left', fontsize=10.5, weight='bold')
    items = [('1. Line coupons (a)\nfit launch E, track $\\gamma$,\nreceiver $\\Gamma_r$', LAUNCH),
             ('2. Build each port fixture\nlaunch E + 25.824 mm feed\n(same $\\gamma$)', LAUNCH),
             ('3. Coupler files (b)\nfit $\\mathbf{S}_{core}$ with the fixtures,\nloads and $\\Gamma_r$', CORE)]
    for k, (text, c) in enumerate(items):
        x0 = 2+k*34
        box(ax, x0, 0.3, 28, 2.4, c, text, fs=8.5)
        if k < 2:
            arrow(ax, x0+28.5, 1.5, x0+33.5, 1.5)
    ax.set_xlim(-1, 101)
    ax.set_ylim(0, 3.0)


TOP, BOT = 1.3, -1.3   # rightward waves on top, leftward waves below


def uturn(ax, x, side, label, color='#c0392b'):
    """Reflection at a face at x. side='L': wave arrives from the left (top) and goes
    back left (bottom); side='R': arrives from the right (bottom), goes back right (top)."""
    if side == 'L':
        a, b, rad, tx = (x-1.4, TOP), (x-1.4, BOT), -0.9, x-3.0
    else:
        a, b, rad, tx = (x+1.4, BOT), (x+1.4, TOP), -0.9, x+3.0
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle='-|>', mutation_scale=11, color=color, lw=1.4,
                                 connectionstyle=f'arc3,rad={rad}'))
    ax.text(tx, 0, label, ha='center', va='center', fontsize=11, color=color, weight='bold',
            bbox=dict(fc='white', ec='none', pad=0.5))


def wave(ax, x0, x1, y, label=None, color='black', fs=10):
    ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle='-|>', mutation_scale=11,
                                 color=color, lw=1.2))
    if label:
        ax.text((x0+x1)/2, y+(0.35 if y > 0 else -0.35), label, ha='center',
                va='bottom' if y > 0 else 'top', fontsize=fs, color=color)


def generic(ax):
    ax.set_title('(a) The identity: a two-port S with a load Γ on port 2',
                 loc='left', fontsize=10.5, weight='bold')
    box(ax, 0, -2.2, 11, 4.4, VNA, 'VNA port 1\n(calibrated:\nsends $a_1$,\nmeasures $b_1$)', fs=8.5)
    box(ax, 36, -2.4, 20, 4.8, '#d9d9d9', 'two-port\nS', fs=11, bold=True)
    box(ax, 82, -2.2, 11, 4.4, '#cfe3c6', 'load\nΓ', fs=11, bold=True)
    wave(ax, 11.5, 35.5, TOP, '$a_1$ (incident)')
    wave(ax, 35.5, 11.5, BOT, '$b_1$ out: no reflection back,\nthe calibrated port absorbs it', fs=8.5)
    wave(ax, 56.5, 81.5, TOP, '$b_2$ (leaves port 2)')
    wave(ax, 81.5, 56.5, BOT, '$a_2=\\Gamma b_2$ (comes back)')
    ax.text(46, TOP+1.6, '$S_{21}$: through, left → right', ha='center', fontsize=9)
    ax.text(46, BOT-1.6, '$S_{12}$: through, right → left', ha='center', va='top', fontsize=9)
    uturn(ax, 36, 'L', '$S_{11}$')
    uturn(ax, 56, 'R', '$S_{22}$')
    uturn(ax, 82, 'L', 'Γ')
    ax.text(69, -4.6, 'mirrors facing each other: $S_{22}$ (two-port, wave arriving from the right)'
            ' and Γ (load, wave arriving from the left)\n→ bounces $(S_{22}\\Gamma)^n$', ha='center',
            va='top', fontsize=8.5, style='italic')
    ax.set_xlim(-1, 101)
    ax.set_ylim(-6.6, 4.6)


def coupon_reflections(ax):
    ax.set_title('(b) Line coupon: every reflection and transmission in the model',
                 loc='left', fontsize=10.5, weight='bold')
    box(ax, 0, -2.2, 8, 4.4, VNA, 'VNA\nport 1', fs=9)
    box(ax, 18, -2.4, 13, 4.8, LAUNCH, 'launch A', fs=10, bold=True)
    box(ax, 69, -2.4, 13, 4.8, LAUNCH, 'launch B\n(mirrored)', fs=10, bold=True)
    box(ax, 92, -2.2, 9, 4.4, VNA, 'VNA\nport 2\n(receiver)', fs=8.5)
    ax.plot([31, 69], [0, 0], color=TRACK, lw=5, zorder=0)
    ax.text(50, 0, 'track $\\ell$', ha='center', va='center', fontsize=9,
            bbox=dict(fc='white', ec='none', pad=1))
    wave(ax, 8.5, 17.5, TOP)
    wave(ax, 17.5, 8.5, BOT)
    wave(ax, 31.5, 68.5, TOP, '$x=e^{-\\gamma\\ell}$')
    wave(ax, 68.5, 31.5, BOT, '$x=e^{-\\gamma\\ell}$')
    wave(ax, 82.5, 91.5, TOP)
    wave(ax, 91.5, 82.5, BOT)
    ax.text(24.5, TOP+1.6, '$e_{10}$', ha='center', fontsize=10)
    ax.text(24.5, BOT-1.6, '$e_{01}$', ha='center', va='top', fontsize=10)
    ax.text(75.5, TOP+1.6, '$e_{01}$', ha='center', fontsize=10)
    ax.text(75.5, BOT-1.6, '$e_{10}$', ha='center', va='top', fontsize=10)
    uturn(ax, 18, 'L', '$e_{00}$')
    uturn(ax, 31, 'R', '$e_{11}$')
    uturn(ax, 69, 'L', '$e_{11}$')
    uturn(ax, 82, 'R', '$e_{00}$')
    uturn(ax, 92, 'L', '$\\Gamma_r$')
    ax.text(4, -2.6, 'no reflection:\ncalibrated', ha='center', va='top', fontsize=8)
    ax.text(50, -4.4, 'connector-side faces reflect $e_{00}$; track-side faces reflect $e_{11}$; '
            '$t=e_{10}e_{01}$.  For the terminated S11 the receiver is replaced by a load with '
            'Γ = 0.', ha='center', va='top', fontsize=8.5, style='italic')
    ax.set_xlim(-1, 102)
    ax.set_ylim(-6.0, 4.6)


def reflections():
    fig, axes = plt.subplots(2, 1, figsize=(12, 6.6))
    generic(axes[0])
    coupon_reflections(axes[1])
    for ax in axes:
        ax.axis('off')
    fig.text(0.01, 0.005, 'Top arrows: waves travelling right.  Bottom arrows: waves travelling left.'
             '  Red U-turns: reflections, labelled with the coefficient used.',
             ha='left', fontsize=8, color='#555555')
    fig.tight_layout()
    fig.savefig(OUT/'reflections_diagram.png', dpi=150)
    print('wrote', OUT/'reflections_diagram.png')


def main():
    fig, axes = plt.subplots(3, 1, figsize=(12, 10.6),
                             gridspec_kw=dict(height_ratios=[9.9, 11.4, 3.0]))
    line_coupon(axes[0])
    coupler_coupon(axes[1])
    steps(axes[2])
    for ax in axes:
        ax.axis('off')
    fig.text(0.01, 0.005, 'Orange: unknown, removed.   Grey: track of known length.   '
             'Blue: the part we want.', ha='left', fontsize=8, color='#555555')
    fig.text(0.99, 0.005, 'Schematic, not to scale.', ha='right', fontsize=8, color='#555555')
    fig.tight_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT/'setup_diagram.png', dpi=150)
    print('wrote', OUT/'setup_diagram.png')
    reflections()


if __name__ == '__main__':
    main()
