import unittest
import numpy as np
from coupler.validation_pipeline import reconstruct,rotation_is_exact,ROT


class Reconstruction(unittest.TestCase):
    def test_copper_rotation(self):self.assertTrue(rotation_is_exact())

    def test_known_network_with_unwanted_incident_waves(self):
        rng=np.random.default_rng(42)
        s=rng.normal(size=(4,4))+1j*rng.normal(size=(4,4))
        s=(s+s.T)/2;s=(s+s[np.ix_(ROT,ROT)])/2;s*=.8/np.linalg.svd(s,compute_uv=False)[0]
        a=np.array([[1,.02j,.03+.01j,-.01j],[.04,1,-.02j,.01]],complex)
        b=a@s.T
        recovered,condition=reconstruct(a[:,:,None],b[:,:,None],ROT)
        np.testing.assert_allclose(recovered[0],s,atol=1e-13)
        self.assertLess(condition[0],1.2)

    def test_uniform_two_port(self):
        s=np.array([[.03,.8j],[.8j,.03]])
        a=np.array([[1,.04j]]);b=a@s.T
        recovered,_=reconstruct(a[:,:,None],b[:,:,None],np.array([1,0]))
        np.testing.assert_allclose(recovered[0],s,atol=1e-13)


if __name__=='__main__':unittest.main()
