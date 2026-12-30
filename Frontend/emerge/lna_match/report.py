"""Figures and numbers of the note 'LNA Matching': python -m lna_match.report [numbers|figures]"""
import sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .analyse import load, lna, nf, gopt, noise, stage, cascade, flip, db, Z, GAM, G
from .model import copper, W, NECK_W, PAD_L, PAD_W, PITCH
plt.rcdefaults()                                  # EMerge sets its own plot style
OUT = Path(__file__).resolve().parents[3]/'Notes/FunRad/images/lna'
INK, SOFT, GRID, CU, BLUE, RED, GREY, PALE = '#0b0b0b', '#52514e', '#c9c8c3', '#d98a4e', '#2a78d6', '#eb6834', '#8a8984', '#e6e5e0'
MIX = 10**(-9.5/20)                               # ADL5380 RF port at 5.8 GHz, datasheet figure 79
F_MIX, N, F0 = 10**1.55, 20000, 5.8
C = {k: load(k) for k in ('out_curve', 'in_curve', 'ref_out', 'ref_in')}; JO, JI = C['out_curve'][2], C['in_curve'][2]


def at(name, f):
    """Simulated match at any frequency between the simulated points (polynomial through all points)."""
    x, s, _ = C[name]; f = np.atleast_1d(f); o = np.empty((len(f), 2, 2), complex); n = min(len(x)-1, 5)
    for a in (0, 1):
        for b in (0, 1): o[:, a, b] = np.polyval(np.polyfit(x-F0, s[:, a, b], n), f-F0)
    return o
def one(name): f, s, _ = load(name); return s[int(np.argmin(abs(f-F0)))][None]
receiver = lambda n, g: 10*np.log10(10**(n/10)+(F_MIX-1)/10**(g/10))          # LNA and mixer
CASES = (('Plain lines', 'ref_in', 'ref_out'), ('Input piece only', 'in_curve', 'ref_out'), ('Output piece only', 'ref_in', 'out_curve'), ('Both pieces', 'in_curve', 'out_curve'))


def ripple(s, n=361):
    """Gain into the mixer against the electrical length of a loss-free 50 ohm line between them."""
    t = np.exp(-1j*np.linspace(0, 2*np.pi, n)); return db(s[0, 1, 0])+10*np.log10(1-MIX**2)-db(1-s[0, 1, 1]*MIX*t)


def spread(n=N, seed=4, plain=False):
    """Random tolerances. Chip: +-20 % resistance, +-3 ohm (output) and +-6 ohm (input) reactance, +-0.2 mm at the pin; board and parts: simulated single changes, scaled."""
    r = np.random.default_rng(seed); u = lambda a=1.: r.uniform(-a, a, n); amp = np.repeat(lna(F0), n, 0)
    for i, x in ((0, 6), (1, 3)):
        z = Z(amp[:, i, i]); e = np.exp(-2j*G.imag*u(.2)); amp[:, i, i] = GAM(z.real*(1+u(.2))+1j*(z.imag+u(x)))*e
    def piece(k):
        if plain: return np.repeat(one('ref_'+k), n, 0)
        b = one(k+'_curve'); d = lambda c: one(f'{k}_{c}')-b; v = lambda a: a[:, None, None]
        return b+v(u())*(one(k+'_er47')-one(k+'_er43'))/2+v(r.uniform(0, 1, n))*d('etch')+v(u())*(.25/.6)*d('cap27')+v(u())*d('esl35')+(v(r.uniform(0, 1, n))*d('srf8') if k == 'out' else 0)
    si, so = piece('in'), piece('out'); f = np.full(n, F0); s = stage(f, si, so, amp); return s, noise(si, f)


def numbers():
    a = lna(F0)[0]; print('LNA at 5.8: Zin', Z(a[0, 0]).round(1), 'Zout', Z(a[1, 1]).round(1), 'Gamma_opt Z', Z(gopt(F0)).round(1), 'NF 50', nf(0j, F0).round(2))
    for band in ((F0,), (5.725, 5.875), (5.7, 5.9)):
        print('---', band)
        for t, i, o in CASES:
            f = np.array(band); si, so = at(i, f), at(o, f); s, n = stage(f, si, so), noise(si, f); g = db(s[:, 1, 0]); w = ripple(s[-1:])
            print(f'{t:18s} RLin', (-db(s[:, 0, 0])).round(1), 'RLout', (-db(s[:, 1, 1])).round(1), 'G', g.round(1), 'NF', n.round(2), 'NF+mixer', receiver(n, g).round(2), 'into mixer %.1f..%.1f' % (w.min(), w.max()))
    s = stage(np.array([F0]), at('in_curve', F0), at('out_curve', F0)); full = cascade(flip(at('in_curve', F0)), lna(F0)); fo = cascade(lna(F0), at('out_curve', F0))
    gl = at('out_curve', F0)[0, 0, 0]; gs = at('in_curve', F0)[0, 0, 0]; go = full[0, 1, 1]; gi = fo[0, 0, 0]
    print('load at pin', abs(gl).round(3), np.degrees(np.angle(gl)).round(1), Z(gl).round(1), 'goal', Z(np.conj(go)).round(1), '| source at pin', abs(gs).round(3), np.degrees(np.angle(gs)).round(1), Z(gs).round(1), 'goal gain', Z(np.conj(gi)).round(1), 'goal noise', Z(gopt(F0)).round(1), 'NF there %.2f' % nf(gs, F0))
    for n in ('in_curve', 'out_curve', 'ref_in', 'ref_out'): q = one(n)[0]; print('loss', n, round(-10*np.log10(abs(q[1, 0])**2/(1-abs(q[0, 0])**2)), 2))
    print('single changes: input piece / output piece'); io, oo = one('in_curve'), one('out_curve')
    for c in ('curve', 'er43', 'er47', 'etch', 'cap27', 'esl35', 'srf8', 'fast', 'fine'):
        i = one('in_'+c) if c != 'srf8' else io; o = one('out_'+c); q = stage(np.array([F0]), i, o)[0]; print(f'{c:6s} RLin {-db(q[0,0]):.1f} RLout {-db(q[1,1]):.1f} G {db(q[1,0]):.2f} NF {noise(i, np.array([F0]))[0]:.2f}')
    for p in (True, False):
        s, n = spread(plain=p); q = lambda v: np.percentile(v, [5, 50, 95]).round(2); print('tolerances', 'plain' if p else 'matched', 'RLin', q(-db(s[:, 0, 0])), 'RLout', q(-db(s[:, 1, 1])), 'G', q(db(s[:, 1, 0])), 'NF', q(n))


def clean(ax): ax.grid(color=PALE, lw=.8); ax.set_axisbelow(True); ax.tick_params(length=0); [ax.spines[k].set_visible(False) for k in ('top', 'right')]
def save(fig, name): fig.savefig(OUT/name, dpi=160, bbox_inches='tight', facecolor='white'); plt.close(fig)


def frequency():
    f = np.linspace(5.4, 6., 121); fig, axs = plt.subplots(2, 2, figsize=(10, 6.6), sharex=True); fig.subplots_adjust(hspace=.28, wspace=.22)
    res = {t: (lambda si, so: (stage(f, si, so), noise(si, f)))(at(i, f), at(o, f)) for t, i, o in CASES}
    for ax, title, get in zip(axs.flat, ('Gain (dB)', 'Noise figure, LNA with mixer (dB)', 'Input return loss (dB)', 'Output return loss (dB)'),
                              (lambda s, n: db(s[:, 1, 0]), lambda s, n: receiver(n, db(s[:, 1, 0])), lambda s, n: -db(s[:, 0, 0]), lambda s, n: -db(s[:, 1, 1]))):
        ax.axvspan(5.725, 5.875, color='#eef0f3', lw=0)
        for t, col in (('Plain lines', GREY), ('Both pieces', BLUE)): ax.plot(f, get(*res[t]), color=col, lw=2, label={'Plain lines': 'plain 50 Ω lines', 'Both pieces': 'with both pieces'}[t])
        ax.set_title(title, loc='left', fontsize=11, color=INK); clean(ax); ax.set_xlim(5.4, 6)
    axs[0, 0].set_ylim(14, 24); axs[0, 1].set_ylim(0, 3.5); axs[1, 0].set_ylim(0, 15); axs[1, 1].set_ylim(0, 30); axs[0, 0].legend(frameon=False, loc='lower left', fontsize=10)
    axs[0, 1].text(5.8, .12, 'radar band', ha='center', fontsize=9, color=SOFT); [a.set_xlabel('Frequency (GHz)') for a in axs[1]]; save(fig, 'lna_match_frequency.png')


def line_length():
    fig, ax = plt.subplots(figsize=(8, 3.8)); mm = np.linspace(0, 2*np.pi, 361)/2/G.imag
    for t, i, o, col in (('plain 50 Ω line at the output', 'in_curve', 'ref_out', GREY), ('with the output piece', 'in_curve', 'out_curve', BLUE)):
        y = ripple(stage(np.array([F0]), at(i, F0), at(o, F0))); ax.plot(mm, y, color=col, lw=2); ax.text(mm[-1]*.42, y.min()-.75, t, ha='center', fontsize=10.5, color=INK); print(t, y.min().round(2), y.max().round(2))
    clean(ax); ax.set(xlim=(0, mm[-1]), ylim=(12, 24), xlabel='Length of the 50 Ω line between LNA and mixer (mm)', ylabel='Gain into the mixer (dB)'); save(fig, 'lna_line_to_mixer.png')


def top_view():
    fig, axs = plt.subplots(2, 1, figsize=(10, 8.8), gridspec_kw=dict(height_ratios=(3.3, 4.1), hspace=.05))
    for ax, side, j, m in ((axs[0], 'in', JI, -1), (axs[1], 'out', JO, 1)):
        w, l, n = j['w'], j['l'], j['neck']; rects, xc, ch = copper(side, w, l, n); xe = xc+PITCH/2+PAD_L/2
        X = lambda x: m*x
        def box(x0, y0, x1, y1, **k): ax.add_patch(plt.Rectangle((min(X(x0), X(x1)), y0), abs(x1-x0), y1-y0, **k))
        for r in rects[1:]: box(*r, fc=CU, ec='none')
        box(xe-.05, -W/2, xe+.8, W/2, fc=CU, ec='none')
        for k, pin in enumerate((1, 2, 3, 4) if side == 'in' else (8, 7, 6, 5)):   # pins 0.5 mm apart, the RF pin is the second from the top
            y = (1-k)*.5; box(-.35, y-.125, .35, y+.125, fc='none' if k == 1 else '#efe2d6', ec=INK, lw=1, ls='--' if k == 1 else '-', zorder=4); ax.text(X(-.5), y, str(pin), ha='center', va='center', fontsize=10, color=SOFT)
        box(-2., -1.25, 0, .75, fc='#f4f3f0', ec=SOFT, lw=1.2, zorder=0); ax.text(X(-1.25), -.25, 'QPL9504', ha='center', va='center', fontsize=12, color=SOFT)
        ax.plot(0, 0, '+', color=INK, ms=12, mew=1.5, zorder=6)
        box(xc-.5, -.25, xc+.5, .25, fc='#2f2f2f', ec='none', zorder=3); ax.text(X(xc), .48, '3.3 pF', ha='center', va='bottom', fontsize=11, color=INK)
        ax.text(X(xe+.88), 0, 'antenna' if side == 'in' else 'mixer', ha='right' if m < 0 else 'left', va='center', fontsize=12, color=SOFT)
        if ch: box(ch[0]-.25, ch[1]-1., ch[0]+.25, ch[1], fc='#6b6a66', ec='none', zorder=3); box(ch[0]-PAD_W/2, ch[1]-1-PAD_L/2, ch[0]+PAD_W/2, ch[1]-1+PAD_L/2, fc=CU, ec='none', zorder=2); ax.text(X(ch[0]+.45), ch[1]-.6, '12 nH choke\nto 5 V', ha='left', va='center', fontsize=11, color=INK)
        def dim(a, b, text, off, ha='center'):
            ax.annotate('', (X(a[0]), a[1]), (X(b[0]), b[1]), arrowprops=dict(arrowstyle='<|-|>', color=BLUE, lw=1.4, shrinkA=0, shrinkB=0, mutation_scale=12)); ax.text(X((a[0]+b[0])/2)+off[0], (a[1]+b[1])/2+off[1], text, ha=ha, va='center', fontsize=12, color=INK)
        yb = -w/2-.35
        for x in (n, n+l): ax.plot([X(x)]*2, [-w/2, yb-.08], color=BLUE, lw=.8)
        dim((n, yb), (n+l, yb), f'{l:.1f} mm', (0, -.2)); xm = n+l*.5; dim((xm, -w/2), (xm, w/2), f'{w:.1f} mm', (.1, .28) if side == 'out' else (0, w/2+.2), 'left' if side == 'out' else 'center')
        ax.plot([0, 0], [.2, 1.42], color=BLUE, lw=.8); ax.plot([X(n)]*2, [w/2, 1.42], color=BLUE, lw=.8); dim((0, 1.35), (n, 1.35), f'{n:.1f} mm', (0, .2))
        ax.set_xlim(*((-(xe+2.), 2.3) if m < 0 else (-2.3, xe+1.7))); ax.set_ylim(-1.55 if side == 'in' else -2.35, 1.75); ax.set_aspect('equal'); ax.axis('off')
        ax.set_title(('Input: pin 2' if side == 'in' else 'Output: pin 7')+f', neck {NECK_W} mm wide, 50 Ω lines {W} mm wide', fontsize=12, color=INK, loc='left')
    save(fig, 'lna_match_dimensions.png')


# ---- Smith charts: what the LNA sees, from 50 ohm to the pin ----
def ms(w, h=.21, er=4.5, t=.035):
    """Impedance and wavelength (mm) of a microstrip at 5.8 GHz, Hammerstad."""
    u = (w+t/np.pi*(1+np.log(2*h/t)))/h; e = (er+1)/2+(er-1)/2*((1+12/u)**-.5+(.04*(1-u)**2 if u < 1 else 0))
    return (60/np.sqrt(e)*np.log(8/u+u/4) if u < 1 else 120*np.pi/np.sqrt(e)/(u+1.393+.667*np.log(u+1.444))), 299.792458/F0/np.sqrt(e)
def through(z, zc, mm, lam): t = np.tan(2*np.pi*mm/lam); return zc*(z+1j*zc*t)/(zc+1j*z*t)
def fitted(j, goal):
    """Lengths of wide piece and neck in the line formula that end exactly at the simulated point."""
    (zw, lw), (zn, ln) = ms(j['w']), ms(NECK_W); a, b = np.meshgrid(np.arange(.2, 6, .01), np.arange(0, 2.5, .01), indexing='ij')
    e = abs(GAM(through(through(50+0j, zw, a, lw), zn, b, ln))-goal); i = np.unravel_index(np.argmin(e), e.shape)
    print(f'line formula: wide {zw:.1f} ohm {a[i]:.2f} mm = {360*a[i]/lw:.0f} deg, neck {zn:.0f} ohm {b[i]:.2f} mm = {360*b[i]/ln:.0f} deg, error {e[i]:.3f}'); return (zw, a[i], lw), (zn, b[i], ln)
def circle(ax, c, r, **k): t = np.linspace(0, 2*np.pi, 361); ax.plot(c.real+r*np.cos(t), c.imag+r*np.sin(t), **k)


def smith(path, side, mm, small):
    pt = 4.7 if small else 9; lw = .5 if small else .8; wd = mm/25.4; fig = plt.figure(figsize=(wd, wd*1.27)); ax = fig.add_axes([.01, 1-.98/1.27-.035, .98, .98/1.27])
    t = np.linspace(0, 2*np.pi, 721); ax.plot(np.cos(t), np.sin(t), color=SOFT, lw=1.6*lw); x = np.r_[-np.logspace(3, -3, 600), np.logspace(-3, 3, 600)]; r = np.r_[0, np.logspace(-3, 3, 600)]
    def curve(z, **k): g = GAM(z); ax.plot(g.real, g.imag, **k)
    k = dict(color=GRID, lw=lw, zorder=1)
    for v in (.2, .5, 1, 2, 5): curve(50*(v+1j*x), **k); curve(50*(r+1j*v), **k); curve(50*(r-1j*v), **k)
    ax.plot([-1, 1], [0, 0], **k); f = lambda z: f"{z.real:.0f} {'+' if z.imag >= 0 else chr(8722)} j{abs(z.imag):.0f} Ω" if abs(z.imag) >= .5 else f"{z.real:.0f} Ω"
    j, name = (JI, 'in_curve') if side == 'in' else (JO, 'out_curve'); end = one(name)[0, 0, 0]; (zw, a, l1), (zn, b, l2) = fitted(j, end)
    p1 = GAM(through(50+0j, zw, np.linspace(0, a, 200), l1)); p2 = GAM(through(Z(p1[-1]), zn, np.linspace(0, b, 100), l2))
    for g, col, q in ((p1, BLUE, 118), (p2, RED, 60)):
        ax.plot(g.real, g.imag, color=col, lw=4*lw, zorder=4, solid_capstyle='round'); d = 10 if q > 100 else 12; ax.annotate('', (g[q].real, g[q].imag), (g[q-d].real, g[q-d].imag), arrowprops=dict(arrowstyle='-|>', color=col, lw=3*lw, mutation_scale=8 if small else 17), zorder=5)
    marks = [(0j, '1  50 Ω line', (.12, .2) if side == 'in' else (.1, .3), 'o'), (p1[-1], f'2  after the wide piece\n{f(Z(p1[-1]))}', (-.95, -.74) if side == 'in' else (-.62, -.55), 'o'), (end, f'3  at the LNA pin\n{f(Z(end))}', (-.97, .32) if side == 'in' else (-.55, .5), 'o')]
    k = dict(color=GREY, lw=1.3*lw, ls='--', zorder=2)
    if side == 'in':
        go, rn, fm = gopt(F0), .058, 10**.066; marks += [(go, f'lowest noise\n{f(Z(go))}', (-.35, -.93), '*'), (np.conj(cascade(lna(F0), at('out_curve', F0))[0, 0, 0]), None, (.2, -.8), '*')]
        c = marks[-1][0]; marks[-1] = (c, f'highest gain\n{f(Z(c))}', (.25, -.8), '*')
        for v in (.7, .8, .9):                                                     # circles of equal noise figure
            q = (10**(v/10)-fm)*abs(1+go)**2/(4*rn); cc, rr = go/(1+q), np.sqrt(q*q+q*(1-abs(go)**2))/(1+q); circle(ax, cc, rr, **k); y = cc+rr*np.exp(1j*np.radians(62)); ax.text(y.real, y.imag, f'{v} dB', fontsize=.85*pt, color=SOFT, ha='center', va='center', bbox=dict(fc='white', ec='none', pad=.3), zorder=3)
    else:
        c = np.conj(cascade(flip(at('in_curve', F0)), lna(F0))[0, 1, 1]); marks.append((c, f'goal: highest gain\n{f(Z(c))}', (-.96, .3), '*'))
        for v in (.5, 1.):                              # circles of equal gain below the maximum
            m = 10**(-v/10); a2 = abs(c)**2; cc, rr = m*c/(1-(1-m)*a2), np.sqrt(1-m)*(1-a2)/(1-(1-m)*a2); circle(ax, cc, rr, **k)
    for g, text, xy, m in marks:
        ax.plot(g.real, g.imag, m, ms=(3.6 if small else 8)*(1.7 if m == '*' else 1), color=INK if m == 'o' else '#1f8f4d', mec='white', mew=lw, zorder=8 if m == 'o' else 7)
        ax.annotate(text, (g.real, g.imag), xy, fontsize=pt, color=INK, zorder=6, va='center', bbox=dict(fc='white', ec='none', alpha=.92, pad=.8), arrowprops=dict(arrowstyle='-', color=SOFT, lw=.8*lw))
    ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-1.02, 1.02); ax.set_ylim(-1.02, 1.02); fig.text(.5, .99, f"QPL9504 {'input' if side == 'in' else 'output'} match at 5.8 GHz", ha='center', va='top', fontsize=1.25*pt, color=INK)
    foot = ((f"1 to 2: line piece {j['w']} mm wide, {j['l']} mm long.", BLUE), (f"2 to 3: neck to the pin, {NECK_W} mm wide, {j['neck']} mm long.", '#b8431a'), ('Dashed: equal noise figure of the LNA.' if side == 'in' else 'Dashed: gain 0.5 dB and 1 dB below the maximum.', SOFT), ('End point from an EMerge simulation. Nominal LNA.', SOFT))
    for i, (text, col) in enumerate(foot): fig.text(.03, .135-.041*i, text, fontsize=.93*pt, color=col)
    fig.savefig(path, dpi=300, facecolor='white'); plt.close(fig)


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else ''
    if what != 'figures': numbers()
    if what != 'numbers':
        OUT.mkdir(parents=True, exist_ok=True); frequency(); line_length(); top_view()
        for s in ('input', 'output'): smith(OUT/f'smith_{s}.png', s[:-3], 150, False); smith(OUT/f'smith_{s}_for_schematic.png', s[:-3], 56, True)
