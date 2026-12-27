"""Copper roughness: gradient model (Gold and Helmreich), as in T. Jaschke's thesis, eq. 3.33-3.37.

The conductivity rises smoothly over the rough layer, sigma_r(u) = erfc(-u/(sqrt(2) Rq))/2.
Equation 3.35 with E = J/sigma becomes H' = sigma E, E' = jw mu0 H. The surface impedance
Z = -E/H then obeys Z' = -jw mu0 + sigma Z^2 and is integrated from the solid copper outwards
to the peaks of the profile, 5 Rq in front of the mean plane. That start reproduces 3.36.
"""
from functools import lru_cache
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import erfc

MU0 = 4e-7*np.pi
COPPER = 5.8e7
PEAK = 5                      # rough layer starts this many Rq in front of the mean plane


def skin_depth(f, sigma=COPPER):
    return np.sqrt(1/(np.pi*f*MU0*sigma))


@lru_cache(maxsize=None)
def normalised(ratio):
    """Zs * sigma0 * delta at the peaks, for ratio = Rq/delta; smooth copper gives 1+1j."""
    if ratio == 0:
        return 1+1j
    end = 6*ratio+12          # smooth copper from here on; all lengths in skin depths

    def outwards(s, z):
        return 2j-.5*erfc((s-end)/(np.sqrt(2)*ratio))*z**2
    return solve_ivp(outwards, (0, end+PEAK*ratio), [1+1j], method='BDF', rtol=1e-9, atol=1e-11).y[0, -1]


def surface_impedance(f, rq):
    """Ohm per square of rough copper; rq in metres."""
    d = skin_depth(f)
    return complex(normalised(round(rq/d, 9))/(COPPER*d))


def thesis_fit(ratio):
    """(R, X) in the same units from the fitted equation 3.36a; X is not fitted here."""
    return (1+5.3*ratio**2+11/6*ratio**3)**(46/154)


def nickel_on_copper(f, thickness=4e-6, sigma=1.5e6):
    """ENIG as non-magnetic nickel-phosphorus over smooth copper; both values are assumed, the gold is ignored."""
    z = lambda s: (1+1j)/(s*skin_depth(f, s))
    k = (1+1j)/skin_depth(f, sigma)*thickness
    zn, zc = z(sigma), z(COPPER)
    return complex(zn*(zc+zn*np.tanh(k))/(zn+zc*np.tanh(k)))
