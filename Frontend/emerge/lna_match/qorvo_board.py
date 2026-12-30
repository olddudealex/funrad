"""Test of the datasheet tables: Qorvo's 5-6 GHz evaluation board calculated from them. python -m lna_match.qorvo_board
Known: parts of the board (page 5). Fitted, because not given: the two line lengths and one pad capacitance."""
import numpy as np
from .analyse import lna, db
W58 = 31.5                                                     # mm, assumed wavelength at 5.8 GHz on the 50 ohm track of that board (RO4003C)
GOAL = {5.: (20, 5, 20.6), 5.5: (18, 9.3, 21.6), 6.: (14, 6.2, 20)}      # page 6: input and output return loss, gain
def chain(*m):
    r = np.eye(2, dtype=complex)
    for x in m: r = r@x
    return r
series = lambda z: np.array([[1, z], [0, 1]], complex)
shunt = lambda y: np.array([[1, 0], [y, 1]], complex)
def track(mm, f): t = 2*np.pi*mm*f/5.8/W58; return np.array([[np.cos(t), 50j*np.sin(t)], [1j*np.sin(t)/50, np.cos(t)]])
def cap(c, f): w = 2e9*np.pi*f; return .3+1j*w*.25e-9+1/(1j*w*c)
def abcd(s): (a, b), (c, d) = s; return np.array([[(1+a)*(1-d)+b*c, 50*((1+a)*(1+d)-b*c)], [((1-a)*(1-d)-b*c)/50, (1-a)*(1+d)+b*c]])/(2*c)
AMP = {f: abcd(lna(f)[0]) for f in (5., 5.5, 5.8, 6.)}
def board(d1, d2, cp, f):
    w = 2e9*np.pi*f; m = chain(series(cap(5.6e-12, f)), track(1.5, f), shunt(1/cap(.2e-12, f)+1j*w*cp), track(d1, f), AMP[f], shunt(1/(1j*w*18e-9+3)), track(d2, f), shunt(1/cap(.5e-12, f)+1j*w*cp), track(1.5, f), series(cap(2.7e-12, f)))
    a, b, c, d = m[0, 0], m[0, 1]/50, m[1, 0]*50, m[1, 1]; q = a+b+c+d; return -db((a+b-c-d)/q), -db((-a+b-c+d)/q), db(2/q)


if __name__ == '__main__':
    def miss(p): return sum((10**(-i/20)-10**(-a/20))**2+(10**(-o/20)-10**(-b/20))**2+((g-c)/10)**2 for f, (a, b, c) in GOAL.items() for i, o, g in [board(*p, f)])
    best = min(((x, y, c) for x in np.arange(.2, 3, .2) for y in np.arange(.2, 4, .2) for c in np.arange(0, .41e-12, .05e-12)), key=miss); print('fitted: %.1f mm, %.1f mm, %.2f pF' % (best[0], best[1], best[2]*1e12))
    for f in AMP: print(f, 'calculated RLin %.1f RLout %.1f gain %.1f' % board(*best, f), '| datasheet', GOAL.get(f))
