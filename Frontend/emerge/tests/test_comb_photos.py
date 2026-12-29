"""Artificial photo with a known finger width, blur, noise, tilt and one bright edge."""
import unittest
import numpy as np
from scipy.ndimage import gaussian_filter
from reports import coupler_comb_photos as m


def picture(etch, px=85, fine=4, seed=1):
    a = np.array([-1.0*px, px*1.01, .4, 1.25*px, -.6, -px*.99])
    h, w = int(2.5*px), int(5*px)
    r, c = np.mgrid[0:h*fine, 0:w*fine]/fine
    q = np.linalg.solve(np.array([[a[1], a[2]], [a[4], a[5]]]), np.stack([(c-a[0]).ravel(), (r-a[3]).ravel()])).T
    k = np.zeros(len(q), bool)
    for p in m.POLYGONS:
        if len(p) == 4:                     # finger: keep its root joined to the track
            lo, hi = p.min(0), p.max(0)
            root = lo[1] < -.3
            k |= ((q >= lo+[etch, 0 if root else etch]) & (q <= hi-[etch, etch if root else 0])).all(1)
        else:
            inside = m.Outline(p).contains_points(q)
            for t in np.linspace(0, 2*np.pi, 8, endpoint=False) if etch else ():
                inside &= m.Outline(p).contains_points(q+etch*np.array([np.cos(t), np.sin(t)]))
            k |= inside
    g = gaussian_filter(np.where(k, .75, .17).reshape(h*fine, w*fine), .015*px*fine)
    g = g.reshape(h, fine, w, fine).mean((1, 3))+np.random.default_rng(seed).normal(0, .01, (h, w))
    return g, (a[0]+a[1]*m.CENTRES[0]+1, a[0]+a[1]*m.CENTRES[-1]-1, a[3]+1)


class CombPhotos(unittest.TestCase):
    def test_known_widths(self):
        for etch in (0, .0125, .02):
            g, start = picture(etch)
            r = m.measure(g, m.align(g, *start))
            # Blur widens thin fingers: 60 um reads 64, 70 um reads 72, 100 um reads 100.
            self.assertAlmostEqual(r['finger'].mean(), 100-2000*etch, delta=5 if etch > .015 else 3)
            self.assertAlmostEqual(r['slot'].mean(), 100+2000*etch, delta=5)
            self.assertAlmostEqual(r['track'].mean(), 370-2000*etch, delta=5)


if __name__ == '__main__':
    unittest.main()
