"""The three result plots of the coupler de-embedding note, from saved numbers.

Run from Frontend/emerge: python -m reports.coupler_core, then
python -m reports.coupler_core_figures. It never edits a note.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .coupler_core import DEST, SUBSETS, TARGET, directivity, db
from .coupler_solver_comparison import ASSETS

BOARD = {'H': '#0072b2', 'V': '#d55e00'}
EMERGE, OPENEMS, RAW, INK, NOTE = '#009e73', '#aa4499', '#7b858c', '#1f2a32', '#5b6770'
plt.rcParams.update({'font.size': 10, 'axes.titlesize': 11, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left',
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': NOTE,
                     'text.color': INK, 'axes.labelcolor': INK, 'xtick.color': NOTE, 'ytick.color': NOTE,
                     'legend.frameon': False, 'legend.fontsize': 9})


def simulations():
    e, o = (np.load(ASSETS/f'unshielded_{n}_network50.npz') for n in ('emerge', 'openems'))
    return e['f']/1e9, e['Smat50'], o['f']/1e9, o['Smat50']


def style(ax, ylabel, ylim):
    ax.set(xlabel='Frequency (GHz)', ylabel=ylabel, xlim=(5.3, 6.3), ylim=ylim)
    ax.axvspan(*TARGET, color=NOTE, alpha=.10, lw=0)
    ax.grid(color='#dfe3e6', lw=.7)
    ax.set_axisbelow(True)


def save(fig, name):
    fig.savefig(DEST/name, dpi=160, facecolor='white')
    plt.close(fig)
    print('wrote', DEST/name)


def directivity_figure(z):
    fe, e, fo, o = simulations()
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True, constrained_layout=True)
    for ax, board, word in zip(axes, 'HV', ('Horizontal board', 'Vertical board')):
        raw = -db(z[board+'_raw_ratio'])
        core = np.array([directivity(z[f'{board}_{n}_core']) for n in SUBSETS])
        ax.plot(fo, directivity(o)[:, 0], color=OPENEMS, lw=2, label='openEMS core, no lid')
        ax.plot(fe, directivity(e)[:, 0], 'o-', color=EMERGE, lw=2, ms=6, label='EMerge core, no lid')
        sim = np.median(directivity(z[f'{board}_emerge_+0deg_core']), axis=1)
        ax.plot(z['f'], sim, color=BOARD[board], lw=2, ls=(0, (2, 1.5)), label="measured launch, but e11 from EMerge: median input")
        ax.fill_between(z['f'], core.min(axis=(0, 2)), core.max(axis=(0, 2)), color=BOARD[board], alpha=.2, lw=0,
                        label='measured launch removed: all inputs, line choices')
        ax.plot(z['f'], np.median(core[0], axis=1), color=BOARD[board], lw=2, label='measured launch removed: median input')
        ax.plot(z['f_raw'], np.median(raw, axis=1), color=RAW, lw=1.5, ls=(0, (5, 2)), label='raw files: median input')
        style(ax, 'Directivity (dB)' if board == 'H' else '', (0, 50))
        ax.set_title(word)
        ax.legend(loc='upper right')
    save(fig, 'result_directivity.png')


def core_figure(z):
    fe, e, fo, o = simulations()
    names = ['S11, input match', 'S21, through', 'S31, coupled', 'S41, isolated']
    limits = [(-50, 0), (-4, 1), (-25, -10), (-50, -10)]
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), constrained_layout=True)
    for k, ax in enumerate(axes.flat):
        for board, word in zip('HV', ('H', 'V')):
            s = np.array([db(z[f'{board}_{n}_core'][:, k, 0]) for n in SUBSETS])
            ax.fill_between(z['f'], s.min(0), s.max(0), color=BOARD[board], alpha=.16, lw=0)
            ax.plot(z['f'], s[0], color=BOARD[board], lw=2, label=f'measured core, {word} board')
        ax.plot(fo, db(o[:, k, 0]), color=OPENEMS, lw=2, label='openEMS core, no lid')
        ax.plot(fe, db(e[:, k, 0]), 'o-', color=EMERGE, lw=2, ms=6, label='EMerge core, no lid')
        style(ax, 'dB', limits[k])
        ax.set_title(names[k])
    axes[0, 1].axhline(0, color=NOTE, lw=1)
    axes[0, 0].legend(loc='upper right', ncol=2)
    save(fig, 'result_core.png')


def leakage_figure(z):
    fe, e, _, _ = simulations()
    sim = np.mean(abs(e[:, 3, 0]/e[:, 2, 0]))
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True, constrained_layout=True)
    f = z['f_raw']
    for ax, board, word in zip(axes, 'HV', ('Horizontal board, input P1', 'Vertical board, input P1')):
        ratio, const, echo = z[board+'_raw_ratio'][:, 0], abs(z[board+'_constant'][0]), abs(z[board+'_echo'][:, 0])
        ax.plot(f, abs(ratio), color=RAW, lw=1.5, label='measured isolated / coupled')
        ax.plot(f, abs(z[board+'_constant'][0]+z[board+'_echo'][:, 0]), color=INK, lw=1.2, ls=(0, (5, 2)),
                label='fit: constant + echo')
        ax.plot(f, np.full(len(f), const), color='#0072b2', lw=2.2, label=f'constant part ({-db(const):.1f} dB alone)')
        ax.plot(f, echo, color='#d55e00', lw=2.2, label=f'echo part ({-db(np.median(echo)):.1f} dB alone)')
        ax.plot(fe, np.full(len(fe), sim), 'o-', color=EMERGE, lw=2, ms=6, label=f'EMerge core ({-db(sim):.1f} dB)')
        style(ax, 'Isolated / coupled amplitude' if board == 'H' else '', (0, .7))
        ax.set_title(word)
        ax.legend(loc='upper right')
    save(fig, 'result_leakage.png')


def main():
    z = dict(np.load(DEST/'core_extraction.npz'))
    directivity_figure(z)
    core_figure(z)
    leakage_figure(z)


if __name__ == '__main__':
    main()
