"""QPL9504 (datasheet tables) between the two simulated matches: python -m lna_match.analyse IN OUT  (or no names: list all results)"""
import json, sys
from pathlib import Path
import numpy as np
from detector_match.analyse import gamma50
HERE = Path(__file__).parent; RES = HERE/'results'; PDF = HERE.parents[2]/'Notes/Datasheets/LNA QPL9504.pdf'
T = json.loads((HERE/'qpl9504.json').read_text()); SP, NP = np.array(T['s']), np.array(T['noise'])      # Rev. F, pages 3 and 4: 5 V, 55 mA, at the device leads
FEED, G = 2.0, gamma50()
db = lambda x: 20*np.log10(abs(x)); Z = lambda g: 50*(1+g)/(1-g); GAM = lambda z: (z-50)/(z+50)


def polar(f, t, k, in_db): return np.interp(f, t[:, 0], 10**(t[:, k]/20) if in_db else t[:, k])*np.exp(1j*np.interp(f, t[:, 0], np.unwrap(np.radians(t[:, k+1]))))
def lna(f):
    """S-parameters, shape (n, 2, 2); port 1 = input."""
    f = np.atleast_1d(f); s = np.empty((len(f), 2, 2), complex)
    for k, i, j in ((1, 0, 0), (3, 1, 0), (5, 0, 1), (7, 1, 1)): s[:, i, j] = polar(f, SP, k, True)
    return s
def gopt(f): return polar(f, NP, 2, False)
def nf(gs, f):
    """Noise figure in dB of the LNA for the source reflection gs."""
    fm, rn, go = 10**(np.interp(f, NP[:, 0], NP[:, 1])/10), np.interp(f, NP[:, 0], NP[:, 4]), gopt(f)
    return 10*np.log10(fm+4*rn*abs(gs-go)**2/((1-abs(gs)**2)*abs(1+go)**2))


def load(name):
    """Match with port 1 moved to the centre of the LNA pad and port 2 to the end of the capacitor pad."""
    d = np.load(RES/f'{name}.npz'); f = d['f']/1e9; e = np.exp((G.real*np.sqrt(f/5.8)+1j*G.imag*f/5.8)*2*FEED)
    return f, d['Smat50']*e[:, None, None], json.loads((RES/f'{name}.json').read_text())


def cascade(a, b):
    """a then b; port 2 of a joins port 1 of b."""
    d = 1-a[:, 1, 1]*b[:, 0, 0]; s = np.empty_like(a)
    s[:, 0, 0] = a[:, 0, 0]+a[:, 0, 1]*b[:, 0, 0]*a[:, 1, 0]/d; s[:, 1, 1] = b[:, 1, 1]+b[:, 1, 0]*a[:, 1, 1]*b[:, 0, 1]/d
    s[:, 1, 0] = a[:, 1, 0]*b[:, 1, 0]/d; s[:, 0, 1] = a[:, 0, 1]*b[:, 0, 1]/d; return s
flip = lambda s: s[:, ::-1, ::-1]


def noise(si, f):
    """Noise figure of LNA with input match si (port 1 at the LNA), including the loss of the match."""
    if si is None: return nf(0j, f)
    gs = si[:, 0, 0]; return nf(gs, f)-10*np.log10(abs(si[:, 0, 1])**2/(1-abs(gs)**2))
def stage(f, si=None, so=None, amp=None):
    s = lna(f) if amp is None else amp
    if si is not None: s = cascade(flip(si), s)
    if so is not None: s = cascade(s, so)
    return s
def show(f, s, n): return ' | '.join(f'{x:.3f}: RLin {-db(a[0,0]):.1f} RLout {-db(a[1,1]):.1f} G {db(a[1,0]):.2f} NF {m:.2f}' for x, a, m in zip(f, s, n))


if __name__ == '__main__':
    if len(sys.argv) == 3:
        f, si, ji = load(sys.argv[1]); fo, so, jo = load(sys.argv[2]); assert np.allclose(f, fo)
        for n, a, b in (('none', None, None), ('input', si, None), ('output', None, so), ('both', si, so)): print(f'{n:7s}', show(f, stage(f, a, b), noise(a, f)))
    else:
        for p in sorted(RES.glob('*.npz')):
            f, s, j = load(p.stem); i = int(np.argmin(abs(f-5.8))); g = s[i, 0, 0]
            loss = -10*np.log10(abs(s[i, 1, 0])**2/(1-abs(g)**2)); print(f"{p.stem:9s} {j['side']} w {j['w']} l {j['l']} er {j['Dk']} mesh {j['tetrahedra']} t {j['solve_seconds']:.0f}s  at the pin {abs(g):.3f}<{np.degrees(np.angle(g)):.1f}  Z {Z(g):.1f}  loss {loss:.2f} dB")
