"""Return loss at the attenuator side, with the AD8318 connected at the chip side: python -m detector_match.analyse [NAME ...]"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).parent/'results'; LINE = Path(__file__).parents[1]/'half_wave/results/comb_roughness'
FEED = 2.0
CHIP_F = np.array([5.3, 5.8, 8.0]); CHIP_S = np.array([-.369-.305j, -.326-.286j, -.390-.062j])       # AD8318 datasheet Rev. E, table 4


def chip(f): return np.interp(f, CHIP_F, CHIP_S.real)+1j*np.interp(f, CHIP_F, CHIP_S.imag)


def gamma50():
    """Propagation constant per mm of the 0.37 mm track at 5.8 GHz, from two simulated tracks of 5 and 9 mm."""
    def t(n):
        d = np.load(LINE/f'{n}_rough4.5_comb.npz'); i = int(np.argmin(abs(d['f']-5.8e9))); s = d['Smat50'][i]
        a, b, c, e = s[0, 0], s[0, 1], s[1, 0], s[1, 1]
        return np.array([[(1+a)*(1-e)+b*c, 50*((1+a)*(1+e)-b*c)], [((1-a)*(1-e)-b*c)/50, (1-a)*(1+e)+b*c]])/(2*c), json.loads((LINE/f'{n}_rough4.5_comb.json').read_text())['length_mm']
    (a, la), (b, lb) = t(5), t(9); ev = np.linalg.eigvals(b @ np.linalg.inv(a)); v = ev[np.argmin(abs(ev))]
    return -np.log(v)/(lb-la)


def load(name, g=None):
    d = np.load(HERE/f'{name}.npz'); f = d['f']/1e9; g = gamma50() if g is None else g
    e = np.exp((g.real*np.sqrt(f/5.8)+1j*g.imag*f/5.8)*FEED); s = d['Smat50'].copy()                  # move P1 to the pin, P2 to the capacitor pad
    s[:, 0, 0] *= e**2; s[:, 1, 1] *= e**2; s[:, 0, 1] *= e**2; s[:, 1, 0] *= e**2
    return f, s, json.loads((HERE/f'{name}.json').read_text())


def looking_in(s, c): return s[..., 1, 1]+s[..., 1, 0]*s[..., 0, 1]*c/(1-s[..., 0, 0]*c)              # reflection at P2 with the chip on P1


if __name__ == '__main__':
    g = gamma50(); print('wavelength at 5.8 GHz %.2f mm, loss %.4f dB/mm' % (2*np.pi/g.imag, 8.686*g.real))
    for n in sys.argv[1:] or [p.stem for p in sorted(HERE.glob('*.npz'))]:
        f, s, j = load(n, g); r = looking_in(s, chip(f)); loss = -10*np.log10(abs(s[:, 1, 0])**2*(1-abs(chip(f))**2)/abs(1-s[:, 0, 0]*chip(f))**2)
        print(f"{n:12s} line {j['line']} stub {j['stub']} mesh {j['tetrahedra']} RL", dict(zip(f.round(3).tolist(), (-20*np.log10(abs(r))).round(1).tolist())), 'refl@5.8', np.round(r[np.argmin(abs(f-5.8))], 3), 'power lost dB', loss.round(2))
