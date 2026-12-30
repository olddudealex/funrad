"""Figures and numbers of the note 'Power Detector Matching': python -m detector_match.report"""
import sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .analyse import chip, gamma50, load, looking_in
from .model import copper, PITCH, PAD_L, PAD_W, W
ROOT = Path(__file__).resolve().parents[3]; sys.path.append(str(ROOT/'Frontend/kicad/Frontend_scripts'))
import power_detector_match as old
plt.rcdefaults()                                  # EMerge sets its own plot style
OUT = ROOT/'Notes/FunRad/images/power-detector'
INK, SOFT, GRID, CU, BLUE, RED, GREY = '#0b0b0b', '#52514e', '#c9c8c3', '#d98a4e', '#2a78d6', '#eb6834', '#8a8984'
N = 40000; G = gamma50(); db = lambda r: -20*np.log10(abs(r))
F, S, J = load('curve', G); I = int(np.argmin(abs(F-5.8))); LINE, STUB = J['line'], J['stub']; R = looking_in(S, chip(F))
at58 = lambda n: (lambda f, s, j: looking_in(s, chip(f))[int(np.argmin(abs(f-5.8)))])(*load(n, G))


def random_match(n=N, seed=2):
    """Simulated match with random tolerances; the board and capacitor effects are the simulated single changes, scaled."""
    r = np.random.default_rng(seed); u = lambda a=1.: r.uniform(-a, a, n); z = 50*(1+chip(5.8))/(1-chip(5.8))
    z = z.real*(1+u(.2))+1j*(z.imag+u(6)); c = (z-50)/(z+50)*np.exp(-2j*G.imag*u(.3))                 # chip, and +-0.3 mm at the pin
    out = looking_in(S[I], c); base = at58('b_fast')
    out = out+u()*(at58('t_dk47')-at58('t_dk43'))/2+r.uniform(0, 1, n)*(at58('t_etch50')-base)
    return out+u()*(at58('t_esl35')-at58('t_esl15'))/2+u()*(.25/.6)*(at58('t_cap27')-base)
Zof = lambda g: 50*(1+g)/(1-g)


def ranges():
    m = lambda: old.Model(N); g = random_match(); O = old.OPTIONS; rl = lambda z: old.rl(z)
    rows = [('Datasheet circuit, 52.3 Ω and 1 nF', rl(O['Datasheet circuit, 52.3 ohm'](m()))), ('10 dB attenuator only', rl(O['10 dB attenuator only'](m()))),
            ('1.2 nH coil + 1 pF', rl(O['Match with 1.2 nH coil'](m()))), ('Grounded track + 1 pF', rl(O['Stub match'](m()))), ('Grounded track + 1 pF + 10 dB', rl(O['Stub match + 10 dB'](m()))),
            ('Lines only', db(g)), ('Lines + 6 dB', rl(m().pad(Zof(g), 33, 150))), ('Lines + 10 dB (chosen)', rl(m().pad(Zof(g), *old.PAD)))]
    fig, ax = plt.subplots(figsize=(8.6, 4.2)); ax.axvspan(30, 35, color='#e6e5e0', lw=0, zorder=0); ax.text(32.5, -.9, 'coupler directivity', ha='center', fontsize=9, color=SOFT)
    for i, (k, v) in enumerate(rows):
        a, b, c = np.percentile(v, [5, 50, 95]); col = BLUE if 'chosen' in k else GREY; print(f'{k:36s} worst {a:5.1f} typical {b:5.1f} best {c:5.1f}')
        ax.plot([a, c], [i, i], color=col, lw=6, solid_capstyle='round'); ax.plot(b, i, 'o', ms=9, color=col, mec='white', mew=2); ax.text(c+1, i, f'{b:.0f} dB', va='center', fontsize=9.5, color=INK, bbox=dict(fc='white', ec='none', alpha=.8, pad=.6))
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=10); ax.set_ylim(len(rows)-.4, -1.35); ax.set_xlim(0, 46); ax.grid(axis='x', color='#e6e5e0', lw=.8); ax.set_axisbelow(True); ax.tick_params(length=0)
    ax.set_xlabel('Return loss seen by the coupler at 5.8 GHz (dB), higher is better'); [ax.spines[s].set_visible(False) for s in ('top', 'right', 'left')]
    fig.savefig(OUT/'options.png', dpi=160, bbox_inches='tight', facecolor='white'); plt.close(fig)


def top_view():
    fig, ax = plt.subplots(figsize=(10, 5.6)); rects, xc = copper(LINE, STUB); xe = xc+PITCH/2+PAD_L/2
    for x0, y0, x1, y1 in rects+[(-.9, -W/2, 0, W/2), (xe-.05, -W/2, xe+.9, W/2)]: ax.add_patch(plt.Rectangle((x0, y0), x1-x0, y1-y0, fc=CU, ec='none'))
    ax.add_patch(plt.Rectangle((xc-.5, -.25), 1., .5, fc='#2f2f2f', ec='none', zorder=3)); ax.text(xc, .5, '3.3 pF\n0402', ha='center', va='bottom', fontsize=11, color=INK)
    ax.add_patch(plt.Rectangle((-.5375, -.15), 1.075, .3, fc='none', ec=INK, lw=1.2, ls='--', zorder=4)); ax.plot(0, 0, '+', color=INK, ms=12, mew=1.5, zorder=5)
    ax.annotate('pad of AD8318 pin 14\n(its centre is the start)', (-.2, .16), (-.9, .95), fontsize=11, color=INK, arrowprops=dict(arrowstyle='-', color=SOFT, lw=1))
    def dim(a, b, text, off=(0, 0), ha='center', ext=()):
        ax.annotate('', a, b, arrowprops=dict(arrowstyle='<|-|>', color=BLUE, lw=1.4, shrinkA=0, shrinkB=0, mutation_scale=12)); ax.text((a[0]+b[0])/2+off[0], (a[1]+b[1])/2+off[1], text, ha=ha, va='center', fontsize=12, color=INK)
        for p, q in ext: ax.plot(*zip(p, q), color=BLUE, lw=.8, zorder=6)
    dim((0, -1.2), (LINE, -1.2), f'{LINE:.1f} mm', (0, -.2), ext=[((0, -.2), (0, -1.3))])
    dim((LINE+.55, 0), (LINE+.55, STUB), f'{STUB:.1f} mm', (.12, .45), 'left', [((LINE+W/2, STUB), (LINE+.65, STUB))])
    dim((LINE+.55, 0), (LINE+.55, -STUB), f'{STUB:.1f} mm', (.12, -.45), 'left', [((LINE+W/2, -STUB), (LINE+.65, -STUB))])
    ax.plot([LINE, LINE], [-2.1, 2.1], color=BLUE, lw=.8, ls=(0, (8, 3, 2, 3)), zorder=6); ax.plot([-.9, xe+.9], [0, 0], color=BLUE, lw=.5, ls=(0, (8, 3, 2, 3)), zorder=6)
    ax.text(-.95, 0, 'chip', ha='right', va='center', fontsize=12, color=SOFT); ax.text(xe+.98, 0, 'attenuator', ha='left', va='center', fontsize=12, color=SOFT)
    ax.text(1.9, .3, f'all lines {W} mm wide (50 Ω)', ha='center', va='bottom', fontsize=11, color=INK); ax.text(LINE, 2.2, 'open end, no via', ha='center', va='bottom', fontsize=11, color=INK)
    ax.set_xlim(-1.6, xe+2.4); ax.set_ylim(-2.25, 2.55); ax.set_aspect('equal'); ax.axis('off'); fig.savefig(OUT/'line_match_dimensions.png', dpi=160, bbox_inches='tight', facecolor='white'); plt.close(fig)


def frequency():
    fig, ax = plt.subplots(figsize=(8, 4.2)); ff = np.linspace(5.3, 6.3, 201)
    s = np.empty((201, 2, 2), complex)                                                       # smooth curve through the simulated points
    for a in (0, 1):
        for b in (0, 1): s[:, a, b] = np.polyval(np.polyfit(F-5.8, S[:, a, b], 5), ff-5.8)
    ax.axvspan(5.725, 5.875, color='#eef0f3', lw=0); ax.text(5.8, 51.5, 'radar band', ha='center', fontsize=9.5, color=SOFT)
    ax.plot(ff, np.minimum(db(looking_in(s, chip(ff))), 50), color=BLUE, lw=2); ax.plot(F, db(R), 'o', color=BLUE, ms=7, mec='white', mew=1.5); ax.plot(ff, db(chip(ff)), color=GREY, lw=2)
    ax.text(5.99, 28.5, 'with the lines (simulated)', color=INK, fontsize=10.5); ax.text(5.99, 9.3, 'AD8318 input alone (datasheet)', color=INK, fontsize=10.5)
    ax.set(xlim=(5.3, 6.3), ylim=(0, 54), xlabel='Frequency (GHz)', ylabel='Return loss (dB), higher is better'); ax.grid(color='#e6e5e0', lw=.8); ax.set_axisbelow(True); ax.tick_params(length=0); [ax.spines[k].set_visible(False) for k in ('top', 'right')]
    fig.savefig(OUT/'line_match_frequency.png', dpi=160, bbox_inches='tight', facecolor='white'); plt.close(fig)


def smith(path, mm, small):
    """Path on the Smith chart; mm = width on paper, 300 dpi."""
    pt = 4.7 if small else 9; lw = .5 if small else .8; w = mm/25.4; fig = plt.figure(figsize=(w, w*1.24)); ax = fig.add_axes([.01, .15, .98, .98/1.24]); gam = lambda z: (z-50)/(z+50)
    t = np.linspace(0, 2*np.pi, 721); ax.plot(np.cos(t), np.sin(t), color=SOFT, lw=1.6*lw)
    x = np.r_[-np.logspace(3, -3, 600), np.logspace(-3, 3, 600)]; r = np.r_[0, np.logspace(-3, 3, 600)]
    def curve(z, **k): g = gam(z); ax.plot(g.real, g.imag, **k)
    k = dict(color=GRID, lw=lw, zorder=1)
    for v in (.2, .5, 2, 5): curve(50*(v+1j*x), **k)
    for v in (.2, .5, 1, 2, 5): curve(50*(r+1j*v), **k); curve(50*(r-1j*v), **k)
    ax.plot([-1, 1], [0, 0], **k); curve(1/(1/50+1j*np.linspace(-2, 2, 4001)), color=GREY, lw=1.6*lw, ls='--', zorder=2)
    c = chip(5.8); a = abs(c); goal = np.arccos(-a); turn = (np.angle(c)-goal) % (2*np.pi)             # turn clockwise until the dashed circle
    p1 = c*np.exp(-1j*np.linspace(0, turn, 200)); y = 1/Zof(p1[-1]); p2 = gam(1/(y.real+1j*y.imag*np.linspace(1, 0, 200)))
    for g, col in ((p1, BLUE), (p2, RED)):
        ax.plot(g.real, g.imag, color=col, lw=4*lw, zorder=4, solid_capstyle='round'); ax.annotate('', (g[118].real, g[118].imag), (g[106].real, g[106].imag), arrowprops=dict(arrowstyle='-|>', color=col, lw=3*lw, mutation_scale=8 if small else 17), zorder=5)
    f = lambda z: f"{z.real:.0f} {'+' if z.imag >= 0 else chr(8722)} j{abs(z.imag):.0f} Ω"
    box = dict(fontsize=pt, color=INK, zorder=6, va='center', bbox=dict(fc='white', ec='none', alpha=.92, pad=.8), arrowprops=dict(arrowstyle='-', color=SOFT, lw=.8*lw))
    for g, text, at in ((c, f'1  AD8318 input\n{f(Zof(c))}\nreturn loss {db(c):.0f} dB', (-.72, -.72)), (p1[-1], f'2  after the line\n{f(Zof(p1[-1]))}', (-.42, .72)), (0j, '3  after the stubs\n50 Ω', (.30, .22))):
        ax.plot(g.real, g.imag, 'o', ms=3.6 if small else 8, color=INK, mec='white', mew=lw, zorder=7); ax.annotate(text, (g.real, g.imag), at, **box)
    ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-1.02, 1.02); ax.set_ylim(-1.02, 1.02); fig.text(.5, .985, 'AD8318 input match at 5.8 GHz', ha='center', va='top', fontsize=1.25*pt, color=INK)
    for yy, text, col in ((.108, f'1 to 2: {LINE} mm line from pin 14, turns around the centre.', BLUE), (.06, f'2 to 3: two open stubs, {STUB} mm each, act like a capacitor.', '#b8431a'), (.012, 'Lengths from an EMerge simulation. Nominal chip.', SOFT)): fig.text(.03, yy, text, fontsize=.93*pt, color=col)
    fig.savefig(path, dpi=300, facecolor='white'); plt.close(fig); return turn/2/G.imag, Zof(p1[-1])


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); ranges(); top_view(); frequency(); print('electrical line length mm, impedance', smith(OUT/'smith_for_schematic.png', 56, True)); smith(OUT/'smith.png', 150, False)
