"""One connector launch from two simulated coupons that differ only in length.

Same definition as the measured launch: coax (or SMA) plane to pad centre,
track side referenced to the track's own impedance. Both coupons are mirror
symmetric, so each gives two complex numbers (S11, S21); the four unknowns are
e00 = launch S11, e11 = launch S22, t = S21^2 and the track constant gamma.
"""
import numpy as np
from scipy.optimize import least_squares
from .report_paths import HERE

C0 = 299792458.
PAD_CENTRE_LENGTH = .0148          # 10 mm coupon, pad centre to pad centre, m
# Ground-stitched pair: without the added vias the longer board has a plane
# resonance near 5.8 GHz, so two lengths no longer share the same launch.
STEM = 'result_coax_open_2.8x4.8mm_5p3to6p3GHz_mesh_refined_er4p8'
REAL_STEM = 'result_coax_open_2.8x4.8mm_5p3to6p3GHz_mesh_finer_er4p8'


def coupon(e00, e11, t, gamma, length):
    """(S11, S21) of launch + track + mirrored launch between matched ports."""
    x = np.exp(-gamma*length)
    loop = 1-(e11*x)**2
    return e00+t*x*x*e11/loop, t*x/loop


def extract(f, short, long, l_short, l_long, eps=3.4):
    """Solve frequency by frequency; short/long are (n, 2) arrays of S11, S21."""
    rows = []
    for k, hz in enumerate(f):
        beta = 2*np.pi*hz*np.sqrt(eps)/C0

        def unpack(p):
            return p[0]+1j*p[1], p[2]+1j*p[3], p[4]+1j*p[5], 10*p[6]+1j*beta*p[7]

        def residual(p):
            q = unpack(p)
            z = np.r_[np.array(coupon(*q, l_short))-short[k], np.array(coupon(*q, l_long))-long[k]]
            return np.r_[z.real, z.imag]
        t = short[k, 1]*np.exp((4+1j*beta)*l_short)
        starts = [np.r_[0, 0, e.real, e.imag, t.real, t.imag, .4, 1]
                  for e in .1*np.exp(1j*np.arange(0, 2*np.pi, np.pi/3))]
        best = min((least_squares(residual, s, xtol=1e-14, ftol=1e-14, gtol=1e-14) for s in starts),
                   key=lambda r: (r.cost > 1e-16, np.hypot(*r.x[2:4])))
        assert best.cost < 1e-16, (hz, best.cost)
        rows.append(unpack(best.x))
    e00, e11, t, gamma = np.array(rows).T
    h = np.exp(.5*(np.log(abs(t))+1j*np.unwrap(np.angle(t))))
    return dict(f=np.asarray(f), S11=e00, S22=e11, S21=h, gamma=gamma)


def saved(extra='_stitched', stem=STEM):
    z = np.load(HERE/f'{stem}{extra}.npz')
    s = z['Smat50']
    return np.asarray(z['f']).reshape(-1), np.column_stack([(s[:, 0, 0]+s[:, 1, 1])/2, (s[:, 1, 0]+s[:, 0, 1])/2])


def simulated():
    """Launch from the stitched +0 and +7 mm coupons, checked on the unused +3.5 mm one."""
    f, short = saved()
    _, long = saved('_plus7mm_stitched')
    launch = extract(f, short, long, PAD_CENTRE_LENGTH, PAD_CENTRE_LENGTH+.007)
    _, middle = saved('_plus3p5mm_stitched')
    predicted = np.column_stack(coupon(launch['S11'], launch['S22'], launch['S21']**2, launch['gamma'],
                                       PAD_CENTRE_LENGTH+.0035))
    launch['holdout_error'] = np.abs(predicted-middle)
    return launch


def missing_power(extra, stem=STEM):
    """1 - |S11|^2 - |S21|^2: everything absorbed, radiated or lost in the planes."""
    f, s = saved(extra, stem)
    return f, 1-(abs(s)**2).sum(axis=1)
