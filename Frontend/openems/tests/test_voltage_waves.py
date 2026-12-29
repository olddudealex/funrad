"""Validate the independent voltage-only diagnostic on unequal probe spacing."""
import unittest
import numpy as np
from coupler.port_diagnostics import fit_gamma,separate


class VoltageWaves(unittest.TestCase):
    def test_known_waves_and_propagation(self):
        for g in [2+210j,5+245j]:
            for a,b in [(1+.2j,.01-.02j),(.02j,.8-.3j)]:
                dl,dr=.1e-3,.0926026421875e-3
                x=np.array([-dl,0.,dr]);v=a*np.exp(-g*x)+b*np.exp(g*x)
                fitted=fit_gamma(v,dl,dr,initial=3+230j)
                np.testing.assert_allclose(fitted,g,rtol=1e-7,atol=1e-6)
                np.testing.assert_allclose(separate(v,dl,dr,fitted),[a,b],atol=1e-9)


if __name__=='__main__':unittest.main()
