"""One simulated launch for each width of the L2 opening (length 5.6 mm, top ground 0.5 mm from the pad).

From Frontend/emerge: python -m coupon_10mm.compare_launch_width
Reads saved results only; draws launch_width.png. S22 is the reflection seen from the track, at the pad centre.
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from .launch_extraction import HERE, PAD_CENTRE_LENGTH, extract, saved
from .report_paths import REPORTS

LENGTH, GAP = 5.6, .5


def launch(width, er, length=LENGTH, gap=GAP):
    """None when the +0 / +7 mm pair is not solved yet."""
    stem = f'result_coax_open_{width:g}x{length:g}mm_launch5_mesh_refined'+('' if er == 4.5 else f'_er{er:g}'.replace('.', 'p'))
    names = [f'{extra}_stitched_ground{gap:g}'.replace('.', 'p')+'_half' for extra in ('', '_plus7mm')]
    if not all((HERE/f'{stem}{n}.npz').exists() for n in names):
        return None
    (f, short), (_, long) = (saved(n, stem) for n in names)
    return extract(f, short, long, PAD_CENTRE_LENGTH, PAD_CENTRE_LENGTH+.007)


def db(x):
    return 20*np.log10(np.abs(x))


def figure():
    colours = {2.8: '#d55e00', 2.2: '#0072b2', 2.: '#009e73', 1.8: '#aa4499'}
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 5))
    for er, line, marker in ((4.5, '-', 'o'), (4.8, '--', 's')):
        path = []
        for width, colour in colours.items():
            r = launch(width, er)
            ax.plot(r['f']/1e9, db(r['S22']), color=colour, ls=line, marker=marker, ms=5, lw=2)
            z = r['S22'][np.argmin(abs(r['f']-5.8e9))]
            path.append(z)
            bx.plot(z.real, z.imag, marker, color=colour, ms=10, zorder=3)
            if er == 4.5:
                bx.annotate(f'{width:.1f} mm', (z.real, z.imag), (14, 0), textcoords='offset points', ha='left', va='center', fontsize=10.5)
        bx.plot(np.real(path), np.imag(path), color='#888888', ls=line, lw=1.2)
    ax.axhline(-30, color='#444444', lw=1.2, ls=':')
    ax.text(5.39, -30.2, 'target', va='top', fontsize=10)
    ax.set(xlim=(5.38, 6.22), ylim=(-42, -18), xlabel='Frequency, GHz', ylabel='Reflection of one launch, S22, dB')
    ax.set_title('Reflection for each width of the L2 opening', loc='left', fontsize=11.5)
    t = np.linspace(0, 2*np.pi, 200)
    bx.fill(10**-1.5*np.cos(t), 10**-1.5*np.sin(t), color='#009e73', alpha=.12, lw=0)
    bx.text(-.036, 0, 'better than\n−30 dB', ha='right', va='center', fontsize=10)
    bx.plot(0, 0, '+', color='#222222', ms=12)
    bx.set(xlim=(-.095, .095), ylim=(-.095, .095), xticks=(-.05, 0, .05), yticks=(-.05, 0, .05), aspect='equal', xlabel='Real part of S22', ylabel='Imaginary part of S22')
    bx.set_title('The same at 5.8 GHz; the cross is a perfect launch', loc='left', fontsize=11.5)
    for a in (ax, bx):
        a.grid(color='#e5e5e5', lw=.8)
        a.set_axisbelow(True)
        a.spines[['top', 'right']].set_visible(False)
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], color=c, lw=3, label=f'{w:.1f} mm wide') for w, c in colours.items()]
    handles += [Line2D([], [], color='#555555', ls='-', marker='o', label='Dk 4.5'), Line2D([], [], color='#555555', ls='--', marker='s', label='Dk 4.8')]
    fig.legend(handles=handles, ncol=6, loc='lower center', frameon=False)
    fig.tight_layout(rect=(0, .07, 1, 1))
    fig.savefig(REPORTS/'assets/launch/launch_width.png', dpi=140, facecolor='white')


def main():
    for er in (4.5, 4.8):
        print('Dk', er)
        for width in (2.8, 2.6, 2.4, 2.2, 2., 1.8, 1.6):
            r = launch(width, er)
            if r is None:
                continue
            k = np.argmin(abs(r['f']-5.8e9))
            z = r['S22'][k]
            print(f"  {width:.1f} mm  S22 {z.real:+.3f}{z.imag:+.3f}j  {db(z):6.1f} dB, 5.4-6.2 GHz {db(r['S22']).min():.1f}..{db(r['S22']).max():.1f}"
                  f" | S11 {db(r['S11'][k]):6.1f} dB, max {db(r['S11']).max():.1f} | S21 {db(r['S21'][k]):.2f} dB")

    figure()


if __name__ == '__main__':
    main()
