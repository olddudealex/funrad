"""Cross-check of four_way: 1:4 divider calculated from the finished 1:2 result (r_bare or r_fast) and an ideal-shape 50 ohm track. python -m wilkinson.cascade"""
import sys
from pathlib import Path
import numpy as np
RES = Path(__file__).parent/'results'


def join(S, pairs):
    """Connect port pairs of one S matrix."""
    S = S.copy(); n = len(S); used = [p for q in pairs for p in q]; keep = [i for i in range(n) if i not in used]
    X = np.zeros((len(used),)*2)
    for i in range(0, len(used), 2): X[i, i+1] = X[i+1, i] = 1
    return S[np.ix_(keep, keep)]+S[np.ix_(keep, used)]@np.linalg.solve(X-S[np.ix_(used, used)], S[np.ix_(used, keep)])


def block(*ms):
    n = sum(map(len, ms)); S = np.zeros((n, n), complex); i = 0
    for m in ms: S[i:i+len(m), i:i+len(m)] = m; i += len(m)
    return S


def track(f, mm, er_eff=3.35, loss_db_per_mm=.03):          # loss: typical of this board, only for the levels
    t = 10**(-loss_db_per_mm*mm/20)*np.exp(-2j*np.pi*f*np.sqrt(er_eff)*mm*1e-3/299792458); return np.array([[0, t], [t, 0]])


def four(S, f, mm):
    # 0-2 first divider, 3-5 upper, 6-8 lower, 9-10 and 11-12 tracks; the feed tracks of the 1:2 model are taken off
    feed = [2., 2.+.3+1.2*np.sqrt(2)]; c = [1/track(f, x)[0, 1] for x in (feed[0], feed[1], feed[1])]; S = S*np.outer(c, c)
    T = block(S, S, S, track(f, mm), track(f, mm)); return join(T, [(1, 9), (10, 3), (2, 11), (12, 6)])


if __name__ == '__main__':
    db = lambda v: np.round(20*np.log10(abs(v)), 1)
    for name in ('r_bare', 'r_fast'):
        d = np.load(RES/f'{name}.npz')
        for f, s in zip(d['f'], d['Smat50']):
            q = four(s, f, 4.81); print(f'{name} {f/1e9:.2f} S11 {db(q[0,0])} S21 {np.round(20*np.log10(abs(q[1,0])),2)} S22 {db(q[1,1])} S32 {db(q[2,1])} S42 {db(q[3,1])}')
