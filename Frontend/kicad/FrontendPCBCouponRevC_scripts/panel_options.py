"""Sketch only: two ways to put the coupler board and the line board into one panel. Writes panel_options.png."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
R = plt.Rectangle
G, C, L, TAB = '#dfeadf', '#d9e4f3', '#c07010', '#c0392b'


def launch(ax, x, y, d):
    """d: direction from the edge into the board"""
    w, h = (5, 6.3) if d[0] else (6.3, 5)
    ax.add_patch(R((x if d[0] > 0 else x-w if d[0] else x-w/2, y if d[1] > 0 else y-h if d[1] else y-h/2), w, h, color='#b9b9b9', zorder=3))


def lines(ax, height, windows, tens, seventeens, stubs):
    ax.add_patch(R((0, 0), 99.66, height, fc=G, ec='k'))
    for x0, y0, x1, y1 in windows:
        ax.add_patch(R((x0, y0), x1-x0, y1-y0, fc='w', ec='k', zorder=2))
    for x1, ys in ((99.66, [4]), (20.16, tens), (27.16, seventeens)):
        for y in ys:
            launch(ax, 0, y, (1, 0)); launch(ax, x1, y, (-1, 0)); ax.plot([4, x1-4], [y, y], color=L, lw=2, zorder=4)
    for y in stubs:
        launch(ax, 99.66, y, (-1, 0)); ax.plot([90, 95.66], [y, y], color=L, lw=2, zorder=4)


def couplers(ax, x0, y0):
    """The coupler board turned by 90 degrees: 52 x 44 mm"""
    ax.add_patch(R((x0, y0), 52, 44, fc=C, ec='k', zorder=2.5))
    for xc in (12, 39):
        for s in (-1, 1):
            for y, d in ((y0, 1), (y0+44, -1)):
                launch(ax, x0+xc+7*s, y, (0, d))
            ax.plot([x0+xc+v*s for v in (7, 7, .4, .4, 7, 7)], [y0+v for v in (4, 8.5, 15.1, 28.9, 35.5, 40)], color=L, lw=2, zorder=4)
    ax.text(x0+26, y0+22, 'coupler\nboard', ha='center', va='center', fontsize=10, zorder=5)


fig, axes = plt.subplots(1, 2, figsize=(14, 9))
a, b = axes
lines(a, 89, [(20.16, 9, 87, 45), (27.16, 49, 87, 85)], (15, 27, 39), (55, 67, 79), (27, 67)); couplers(a, 23.83, 91)
for x in (35.83, 49.33, 62.83):
    a.add_patch(R((x-1.5, 89), 3, 2, color=TAB, zorder=6))
a.add_patch(R((0, 0), 99.66, 135, fc='none', ec='#777', ls='--')); a.set_title('Panel 1: side by side, 99.66 x 135 mm\nboth boards stay as they are now')
lines(b, 99, [(20.16, 9, 87, 57), (27.16, 60, 87, 95)], (17, 33, 49), (66, 77.5, 89), (22, 77.5)); couplers(b, 33, 11)
for p in ((57.5, 9, 3, 2), (57.5, 55, 3, 2), (85, 22, 2, 3), (85, 41, 2, 3)):
    b.add_patch(R(p[:2], *p[2:], color=TAB, zorder=6))
b.set_title('Panel 2: coupler board inside a window, 99.66 x 99 mm\nline board needs a new layout')
for ax in axes:
    ax.set(aspect='equal', xlim=(-3, 103), ylim=(138, -3), xlabel='mm'); ax.spines[['top', 'right']].set_visible(False)
fig.text(.5, .02, 'red = break-off tabs with small holes, always between two connectors     grey = connector pads     orange = tracks', ha='center')
fig.tight_layout(rect=(0, .04, 1, .97)); fig.savefig('panel_options.png', dpi=90)
