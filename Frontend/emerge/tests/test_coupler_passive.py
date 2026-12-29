import unittest
import numpy as np
from reports.coupler_passive import core,core_seed,launch,launch_seed
from reports.coupler_deembed import core_matrix,embed


class PassiveFits(unittest.TestCase):
    def test_passive_parameterizations(self):
        rng=np.random.default_rng(42)
        for _ in range(100):
            p=rng.normal(size=10);p[6:8]=abs(p[6:8])
            E,gamma,g=launch(p);S,r=core(p)
            for a in [E,S]:
                np.testing.assert_allclose(a,a.T,atol=1e-12)
                self.assertLessEqual(np.linalg.svd(a,compute_uv=False)[0],1+1e-12)
            self.assertGreaterEqual(gamma.real,0)
            self.assertLess(abs(g),1);self.assertLess(abs(r),1)

    def test_consistent_length_shift_preserves_directivity_and_network(self):
        S=core_matrix(.02,.7j,.12,.005j)
        f11=.04;f22=.08j;t=.7*np.exp(.3j);gamma=4+220j
        old=embed(S,f11,f22,t)
        for dl in [-.0023,.0023]:
            q=np.exp(-2*gamma*dl)
            shifted=S/q
            np.testing.assert_allclose(embed(shifted,f11,f22*q,t*q),old,atol=1e-13)
            self.assertAlmostEqual(abs(shifted[2,0]/shifted[3,0]),abs(S[2,0]/S[3,0]))

    def test_thirty_degree_one_way_phase_shift_is_sixty_in_reflection(self):
        p=np.array([.5,.1,.4,.7,-.3,.4,.5,1.1,.1,.2])
        E,_,_=launch(p)
        P=np.diag([1,np.exp(-1j*np.pi/6)])
        changed=P@E@P
        np.testing.assert_allclose(changed[1,1],E[1,1]*np.exp(-1j*np.pi/3))
        np.testing.assert_allclose(changed[0,1],E[0,1]*np.exp(-1j*np.pi/6))
        np.testing.assert_allclose(np.linalg.svd(changed,compute_uv=False),np.linalg.svd(E,compute_uv=False))


if __name__=='__main__':unittest.main()
