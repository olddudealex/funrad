"""All schematic diagrams of the de-embedding theory, in one visual style.

Every figure uses the same scale (100 units = 12 inches, equal aspect), the
same blocks, colours and fonts:
  orange block  launch (removed)        blue arrow  wave travelling right
  blue block    coupler core (wanted)   red arrow   wave travelling left
  grey line     track of known length   dashed line reference plane
Writes assets/deembedding/{setup_diagram,wave_paths,gamma_reference_planes,
four_port_waves}.png and Coupon/assets/launch/{launch_planes,reference_planes}.png.
Run from Frontend/emerge: python -m reports.coupler_deembed_diagram
(reference_planes reads the plane positions saved by coupon_10mm.report_launch)
"""
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

from reports.coupler_deembed import OUT, VAULT, FEED, LINES

LAUNCH, CORE, VNA, LOAD = '#fbd9b0', '#bcd4ee', '#e4e7ea', '#cfe3c6'
EDGE, TRACK, INK, NOTE = '#3d4a54', '#8a959d', '#1f2a32', '#5b6770'
RIGHT, LEFT = '#1f66ad', '#c0392b'
TITLE, TEXT, SMALL, MATH = 12, 10, 9, 12
COUPON_OUT = VAULT/'Frontend/Coupon/assets/launch'


def canvas(height, rows=1, heights=None):
    """Axes of 100 units width; 1 unit is 0.12 inch in every figure."""
    heights = heights or [height]
    fig, axes = plt.subplots(rows, 1, figsize=(12, .12*sum(heights)), squeeze=False,
                             gridspec_kw=dict(height_ratios=heights, hspace=0, left=0, right=1, top=1, bottom=0))
    for ax, h in zip(axes[:, 0], heights):
        ax.set(xlim=(0, 100), ylim=(0, h))
        ax.set_aspect('equal')
        ax.axis('off')
    return fig, list(axes[:, 0])


def save(fig, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, facecolor='white')
    plt.close(fig)
    print('wrote', path)


def title(ax, text):
    ax.text(2, ax.get_ylim()[1]-1.2, text, ha='left', va='top', fontsize=TITLE, weight='bold', color=INK)


def note(ax, x, y, text, **kw):
    kw = dict(dict(ha='center', va='center', fontsize=SMALL, color=NOTE), **kw)
    ax.text(x, y, text, **kw)


def box(ax, x, y, w, h, colour, text, size=TEXT):
    """Block centred vertically on y."""
    ax.add_patch(FancyBboxPatch((x, y-h/2), w, h, boxstyle='round,pad=0,rounding_size=.6',
                                fc=colour, ec=EDGE, lw=1.2, zorder=3))
    ax.text(x+w/2, y, text, ha='center', va='center', fontsize=size, color=INK, zorder=4)


def track(ax, x0, x1, y):
    ax.plot([x0, x1], [y, y], color=TRACK, lw=4.5, solid_capstyle='butt', zorder=1)


def wave(ax, x0, x1, y, text='', above=True):
    colour = RIGHT if x1 > x0 else LEFT
    ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle='-|>', mutation_scale=13, color=colour,
                                 lw=1.6, shrinkA=0, shrinkB=0, zorder=5))
    if text:
        ax.text((x0+x1)/2, y+(.6 if above else -.6), text, ha='center', va='bottom' if above else 'top',
                fontsize=MATH, color=colour, zorder=6)


def turn(ax, x, y, text, side, half=2.6):
    """Reflection at a block face. side='left': the wave came from the left."""
    s = -1 if side == 'left' else 1
    colour = LEFT if side == 'left' else RIGHT
    start, end = (y+half, y-half) if side == 'left' else (y-half, y+half)
    ax.add_patch(FancyArrowPatch((x+s*.6, start), (x+s*.6, end), arrowstyle='-|>', mutation_scale=13,
                                 color=colour, lw=1.6, connectionstyle='arc3,rad=-.75', shrinkA=0, shrinkB=0, zorder=5))
    ax.text(x+s*3.6, y, text, ha='center', va='center', fontsize=MATH, color=colour, zorder=6,
            bbox=dict(fc='white', ec='none', pad=.8))


def plane(ax, x, y0, y1, text='', colour=EDGE, top=True):
    ax.plot([x, x], [y0, y1], color=colour, ls=(0, (4, 3)), lw=1.2, zorder=2)
    if text:
        ax.text(x, y1+.5 if top else y0-.5, text, ha='center', va='bottom' if top else 'top',
                fontsize=SMALL, color=colour)


def span(ax, x0, x1, y, text, colour=EDGE):
    ax.annotate('', xy=(x0, y), xytext=(x1, y),
                arrowprops=dict(arrowstyle='|-|,widthA=.35,widthB=.35', color=colour, lw=1.2, shrinkA=0, shrinkB=0))
    ax.text((x0+x1)/2, y-.7, text, ha='center', va='top', fontsize=SMALL, color=colour,
            bbox=dict(fc='white', ec='none', pad=1), zorder=3)


def legend(ax, y):
    """The same key under every wave diagram."""
    for x0, x1, text in ((24, 30, 'wave travelling right'), (54, 48, 'wave travelling left')):
        wave(ax, x0, x1, y)
        note(ax, max(x0, x1)+1, y, text, ha='left')
    ax.plot([71, 77], [y, y], color=EDGE, ls=(0, (4, 3)), lw=1.2)
    note(ax, 78, y, 'reference plane', ha='left')


def setup():
    fig, (a, b, c) = canvas(0, 3, [26, 36, 15])
    title(a, '(a) Line coupon — measured with three track lengths')
    y = 13.5
    box(a, 2, y, 9, 6, VNA, 'VNA\nport 1')
    box(a, 89, y, 9, 6, VNA, 'VNA\nport 2')
    track(a, 11, 89, y)
    box(a, 14, y, 13, 6, LAUNCH, 'launch A\nSMA + pad')
    box(a, 73, y, 13, 6, LAUNCH, 'launch B\n= A mirrored')
    lengths = ' / '.join(f'{v*1e3:.1f}' for v in LINES.values())
    note(a, 50, y+1.6, f'track, {lengths} mm', fontsize=TEXT, color=INK)
    for x, text in ((14, 'SMA plane'), (27, 'pad centre'), (73, 'pad centre'), (86, 'SMA plane')):
        plane(a, x, y-5, y+5, text)
    span(a, 14, 27, 6.6, 'unknown launch', LEFT)
    span(a, 27, 73, 6.6, 'only loss and phase: $x=e^{-\\gamma\\ell}$')
    span(a, 73, 86, 6.6, 'same unknown launch', LEFT)

    title(b, '(b) Coupler coupon — the same launch on all four ports')
    top, bottom = 25, 13
    for y, left, right in ((top, 'P1\ninput', 'P2\nthrough'), (bottom, 'P3\ncoupled', 'P4\nisolated')):
        track(b, 11, 89, y)
        box(b, 2, y, 9, 6, VNA, left)
        box(b, 89, y, 9, 6, VNA, right)
        box(b, 14, y, 10, 6, LAUNCH, 'launch')
        box(b, 76, y, 10, 6, LAUNCH, 'launch')
        note(b, 32, y+1.6, f'feed {FEED*1e3:.1f} mm', color=INK)
        note(b, 68, y+1.6, f'feed {FEED*1e3:.1f} mm', color=INK)
    box(b, 40, (top+bottom)/2, 20, 18, CORE, 'coupler core\n$\\mathbf{S}_c$\n(what we want)', 11)
    for x, text in ((14, 'SMA plane'), (40, 'core plane'), (60, 'core plane'), (86, 'SMA plane')):
        plane(b, x, 8.5, 29.5, text)
    span(b, 14, 40, 6.8, 'fixture = launch + feed, removed', LEFT)
    span(b, 60, 86, 6.8, 'fixture = launch + feed, removed', LEFT)
    note(b, 50, 2, 'P1 is driven, one port is received by the VNA, the other two are closed with loads A and B.')

    title(c, '(c) Procedure')
    for x, colour, text in ((4, LAUNCH, '1. Fit the line coupons:\nlaunch, $\\gamma$, receiver'),
                            (37, LAUNCH, '2. Build each fixture:\nlaunch + feed'),
                            (70, CORE, '3. Remove four fixtures:\ncore $\\mathbf{S}_c$')):
        box(c, x, 6, 26, 6, colour, text)
    for x in (30.5, 63.5):
        c.add_patch(FancyArrowPatch((x, 6), (x+6, 6), arrowstyle='-|>', mutation_scale=13, color=EDGE, lw=1.6))
    save(fig, OUT/'setup_diagram.png')


def wave_paths():
    fig, (ax,) = canvas(34)
    title(ax, 'One round trip between the two launches')
    y = 17.5
    track(ax, 5, 95, y)
    box(ax, 16, y, 13, 10, LAUNCH, 'launch A')
    box(ax, 71, y, 13, 10, LAUNCH, 'launch B')
    for x, text in ((16, 'SMA plane'), (29, 'pad centre'), (71, 'pad centre'), (84, 'SMA plane')):
        plane(ax, x, y-8.5, y+8.5, text)
    note(ax, 50, y, '  track: $x=e^{-\\gamma\\ell}$ per pass  ', fontsize=TEXT, color=INK,
         bbox=dict(fc='white', ec='none', pad=1), zorder=3)
    wave(ax, 5, 15, y+4, '$a_1$')
    wave(ax, 85, 95, y+4, '$b_2$')
    wave(ax, 36, 64, y+4)
    ax.text(37, y+4.6, '$u$', fontsize=MATH, color=RIGHT, ha='left', va='bottom')
    ax.text(63, y+4.6, '$xu$', fontsize=MATH, color=RIGHT, ha='right', va='bottom')
    wave(ax, 64, 36, y-4)
    ax.text(63, y-4.6, '$e_{11}xu$', fontsize=MATH, color=LEFT, ha='right', va='top')
    ax.text(37, y-4.6, '$e_{11}x^2u$', fontsize=MATH, color=LEFT, ha='left', va='top')
    turn(ax, 71, y, '$e_{11}$', 'left', 4)
    turn(ax, 29, y, '$e_{11}$', 'right', 4)
    note(ax, 50, 5.3, 'After the second reflection the wave is $e_{11}^2x^2u=q\\,u$ and starts the same trip again.',
         fontsize=TEXT, color=INK)
    note(ax, 90, y-4, '$a_2=0$', fontsize=MATH)
    legend(ax, 1.8)
    save(fig, OUT/'wave_paths.png')


def gamma_planes():
    fig, (ax,) = canvas(38)
    title(ax, 'Three reflection coefficients, each looking to the right')
    y = 25
    track(ax, 3, 84, y)
    box(ax, 10, y, 13, 6, LAUNCH, 'launch A')
    box(ax, 57, y, 13, 6, LAUNCH, 'launch B')
    box(ax, 82, y, 14, 6, VNA, 'VNA receiver')
    note(ax, 37, y+1.6, 'track: $x=e^{-\\gamma\\ell}$ per pass', fontsize=TEXT, color=INK)
    for x, low, symbol, text in ((23, 16, '$\\Gamma_L$', 'track + launch B + receiver'),
                                 (57, 11, '$\\Gamma_B$', 'launch B + receiver'),
                                 (82, 6, '$\\Gamma_r$', 'receiver')):
        plane(ax, x, low-.4, y+5)
        wave(ax, x-.4, x-6.5, y+4.4)
        ax.text(x-7, y+4.4, symbol, ha='right', va='center', fontsize=MATH+1, color=LEFT)
        span(ax, x, 96, low, symbol+': '+text)
    legend(ax, 1.8)
    save(fig, OUT/'gamma_reference_planes.png')


def four_port_waves():
    fig, (ax,) = canvas(38)
    title(ax, 'Four fixtures around the core, and the waves at one of them')
    rows = [(27, 'P1', 'P2'), (16, 'P3', 'P4')]
    for y, left, right in rows:
        track(ax, 3, 45, y)
        box(ax, 6, y, 9, 5, LAUNCH, f'fixture\n{left}', SMALL)
        box(ax, 33, y, 9, 5, LAUNCH, f'fixture\n{right}', SMALL)
    box(ax, 18.5, 21.5, 11, 18, CORE, 'core\n$\\mathbf{S}_c$', 11)
    note(ax, 24, 8.5, 'Each fixture touches one port only,\nso the fixture matrices are diagonal.')
    ax.plot([49, 49], [6, 34], color='#cfd5d9', lw=1)
    y = 21.5
    track(ax, 52, 98, y)
    box(ax, 65, y, 13, 10, LAUNCH, 'one fixture\n(port $i$)')
    box(ax, 89, y, 9, 10, CORE, 'core')
    for x, text in ((65, 'SMA plane'), (78, 'core plane')):
        plane(ax, x, y-7.5, y+7.5, text)
    wave(ax, 53, 64, y+4, '$a_i$')
    wave(ax, 64, 53, y-4, '$b_i$', False)
    wave(ax, 79, 88, y+4, '$c_i$')
    wave(ax, 88, 79, y-4, '$d_i$', False)
    note(ax, 74, 8.5, '$b_i=f_{11}a_i+h_f d_i$\n$c_i=h_f a_i+f_{22}d_i$', fontsize=MATH, color=INK)
    legend(ax, 1.8)
    save(fig, OUT/'four_port_waves.png')


def launch_planes():
    """Physical launch (top view) above the two-port it becomes."""
    fig, (ax,) = canvas(45)
    title(ax, 'One launch: the hardware and its S-parameters')
    y = 31
    ax.add_patch(Rectangle((37, y-6), 59, 12, fc='#e3efe4', ec='#7fa08a', lw=1, zorder=0))
    box(ax, 16, y, 17, 5.6, VNA, 'SMA barrel')
    ax.add_patch(Rectangle((33, y-5), 4, 10, fc='#d5dade', ec=EDGE, lw=1.2, zorder=3))
    ax.add_patch(Rectangle((38, y-3.6), 18, 7.2, fc='none', ec=NOTE, lw=1.1, ls=':', zorder=2))
    copper = dict(fc='#d9a441', ec='#8a6420', lw=1)
    ax.add_patch(plt.Polygon([(38, y-1.6), (56, y-1.6), (61, y-.5), (96, y-.5), (96, y+.5), (61, y+.5), (56, y+1.6),
                              (38, y+1.6)], zorder=3, **copper))
    ax.add_patch(Rectangle((37, y-.7), 16, 1.4, fc='#f1dfb4', ec='#8a6420', lw=.8, zorder=4))
    note(ax, 81, y+2.1, 'track, 0.37 mm wide', color=INK)
    note(ax, 59, y-4.6, 'pad 1.2 × 4.8 mm; dotted: L2 opening 2.8 × 4.8 mm', color=INK, ha='left')
    plane(ax, 16, 8, y+7.4, 'connector end\n(nominal cable side)')
    plane(ax, 24, y-5.2, y+4.4, 'EMerge coax port\n(inside the barrel)', NOTE, top=False)
    plane(ax, 47, 8, y+7.4, 'pad centre\n(track plane)')
    y = 14
    track(ax, 4, 96, y)
    box(ax, 16, y, 31, 9, LAUNCH, '')
    ax.text(31.5, y, 'launch as a two-port', ha='center', va='center', fontsize=TEXT, color=INK, zorder=6)
    ax.add_patch(FancyArrowPatch((20, y+2.6), (43, y+2.6), arrowstyle='<|-|>', mutation_scale=12, color=INK, lw=1.4, zorder=6))
    ax.text(31.5, y-2.6, '$S_{21}=S_{12}$: through', ha='center', va='center', fontsize=TEXT, color=INK, zorder=6)
    turn(ax, 16, y, '$S_{11}$', 'left', 3.2)
    turn(ax, 47, y, '$S_{22}$', 'right', 3.2)
    note(ax, 55, y+2.6, '$S_{11}=e_{00}$: reflection seen from the cable', color=INK, ha='left')
    note(ax, 55, y-2.6, '$S_{22}=e_{11}$: reflection seen from the track', color=INK, ha='left')
    legend(ax, 2.2)
    save(fig, COUPON_OUT/'launch_planes.png')


def reference_planes():
    """The 10 mm coupon with the planes of EMerge (top) and of the VNA files (bottom).

    Horizontal positions are to scale. The VNA planes are electrical distances
    from the EMerge port, drawn as the length they would have in PTFE.
    """
    planes = json.loads((COUPON_OUT/'metrics.json').read_text(encoding='utf-8'))['planes']
    tau, extra = planes['s11_beyond_emerge_port_ps'], planes['s21_extra_ps']
    mm = lambda ps: ps*.299792458/2.1**.5                  # PTFE, er 2.1
    X = lambda v: 29.9+2*v                                 # mm from the left board edge -> drawing units
    board, body, port, pad = 20.16, 9.6, 8.1, 2.68
    fig, (a, b) = canvas(0, 2, [27, 42])

    def coupon(ax, y):
        ax.add_patch(Rectangle((X(0), y-4), X(board)-X(0), 8, fc='#e3efe4', ec='#7fa08a', lw=1, zorder=1))
        for edge, s in ((0, 1), (board, -1)):
            at = lambda v: X(edge+s*v)
            for v0, v1, h, colour in ((-body, -1.6, 2.6, VNA), (-1.6, -.1, 3.6, '#d5dade')):
                ax.add_patch(Rectangle((min(at(v0), at(v1)), y-h), abs(at(v1)-at(v0)), 2*h, fc=colour, ec=EDGE, lw=1.1, zorder=2))
            ax.add_patch(plt.Polygon([(at(.28), y-.9), (at(5.08), y-.9), (at(6.27), y-.3), (at(board/2), y-.3), (at(board/2), y+.3),
                                      (at(6.27), y+.3), (at(5.08), y+.9), (at(.28), y+.9)], fc='#d9a441', ec='none', zorder=3))
            ax.text(at(-5.6), y, 'SMA', ha='center', va='center', fontsize=TEXT, color=INK, zorder=4)

    def pads(ax, y, text):
        for x in (pad, board-pad):
            plane(ax, X(x), y-5.4, y+5.4, text)

    title(a, 'EMerge model')
    y = 12
    coupon(a, y)
    pads(a, y, 'pad centre')
    for x in (-port, board+port):
        plane(a, X(x), y-5.4, y+5.4, 'EMerge port', RIGHT)
    span(a, X(-port), X(pad), 5, 'launch in EMerge', RIGHT)
    span(a, X(board-pad), X(board+port), 5, 'same launch', RIGHT)
    span(a, X(pad), X(board-pad), 5, 'track, 14.8 mm')

    title(b, 'VNA files, same 10 mm coupon')
    y = 27
    s11, ideal = -port-mm(tau), board+port+mm(tau)
    s21 = ideal+mm(extra)
    for x0, x1, name in ((-14.4, -body, 'cable from\nVNA port 1'), (board+body, 34.5, 'cable to\nVNA port 2')):
        b.add_patch(Rectangle((X(x0), y-1.5), X(x1)-X(x0), 3, fc='#f3f4f5', ec=TRACK, lw=1, zorder=1))
        b.text(X((x0+x1)/2), y-4.3, name, ha='center', va='center', fontsize=SMALL, color=NOTE)
    coupon(b, y)
    pads(b, y, 'pad centre')
    for x in (-body, board+body):
        plane(b, X(x), y-2.6, y+5.4, 'connector end\n(assumed until now)', NOTE)
    for x, ha in ((-port, 'right'), (board+port, 'left')):
        plane(b, X(x), 13, y+2.6, '', RIGHT)
        note(b, X(x)+(-.8 if ha == 'right' else .8), 13.8, 'EMerge port', ha=ha, color=RIGHT)
    plane(b, X(s11), 13, y+4.6, '', LEFT)
    plane(b, X(ideal), 13, y+4.6, '', NOTE)
    plane(b, X(s21), 13, y+4.6, '', LEFT)
    note(b, X(s11), 11, 'VNA S11 plane', color=LEFT, fontsize=TEXT, weight='bold')
    note(b, X(ideal)-.3, 11, 'S21 should\nend here', ha='right')
    note(b, X(s21)+.3, 11, 'S21 really\nends here', color=LEFT, fontsize=TEXT, weight='bold', ha='left')
    span(b, X(-port), X(s11), 18.6, f'{-tau:.1f} ps = {-mm(tau):.1f} mm', LEFT)
    span(b, X(ideal), X(s21), 18.6, f'{extra:g} ps = {mm(extra):.1f} mm', LEFT)
    note(b, 50, 5.4, f'Removed from every S21 file: {extra:g} ps. After that, S11 and S21 use the same plane at both ends.', color=INK, fontsize=TEXT)
    note(b, 50, 2.4, 'Horizontal positions to scale. The delays are measured; mm is the same delay in the PTFE of the connector (εr 2.1).')
    save(fig, COUPON_OUT/'reference_planes.png')


def main():
    setup()
    wave_paths()
    gamma_planes()
    four_port_waves()
    launch_planes()
    reference_planes()


if __name__ == '__main__':
    main()
