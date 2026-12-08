"""Physical invariants of the Python modal model used by the report."""
import unittest
import numpy as np
from .analytical import response,C


class ModalPhysics(unittest.TestCase):
    def test_lossless_power_conservation(self):
        rng=np.random.default_rng(42)
        for _ in range(100):
            mode=dict(ze=rng.uniform(40,100),zo=rng.uniform(20,60),
                      ee=rng.uniform(2,4),eo=rng.uniform(2,4))
            s=response(np.linspace(1e9,10e9,31),rng.uniform(1,40),mode)
            np.testing.assert_allclose(np.sum(abs(s)**2,axis=-1),1,atol=2e-14)

    def test_matched_modes_phase_beating(self):
        mode=dict(ze=50,zo=50,ee=3.5,eo=3.)
        f=np.linspace(1e9,10e9,101);length=14.
        s=response(f,length,mode)
        np.testing.assert_allclose(s[:,0],0,atol=1e-14)
        np.testing.assert_allclose(s[:,2],0,atol=1e-14)
        half_delta=np.pi*f*length*1e-3*(np.sqrt(3.5)-np.sqrt(3.))/C
        np.testing.assert_allclose(abs(s[:,3])**2,np.sin(half_delta)**2,atol=1e-14)


if __name__=='__main__':unittest.main()
