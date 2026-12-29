"""The FDTD port guides must reproduce the FEM box and apertures."""
import unittest
import numpy as np
from coupler.model import build


class BoxedEnvironment(unittest.TestCase):
    def test_exact_box_and_port_wall_planes(self):
        fdtd,csx,ports,meta=build(mesh_profile='optimized',pulse_bandwidth_ghz=3,environment='boxed')
        self.assertEqual(meta['boundaries'],['PML_8','PML_8','PEC','PEC','PEC','PEC'])
        self.assertEqual(meta['matched_port_width_mm'],1.85)
        np.testing.assert_allclose(meta['grid']['bounds_mm']['y'],[-3.435,3.435],rtol=0,atol=1e-12)
        self.assertAlmostEqual(meta['grid']['bounds_mm']['z'][1],2.5)
        y=np.asarray(csx.GetGrid().GetLines('y'))
        for wall in [-2.175,-.325,.325,2.175]:
            self.assertLess(np.min(abs(y-wall)),1e-10)
        walls=csx.GetPropertiesByName('PEC_port_guide_walls')[0].GetAllPrimitives()
        self.assertEqual(len(walls),6)
        for wall in walls:
            a,b=np.array(wall.GetStart()),np.array(wall.GetStop())
            self.assertTrue(b[0]<=0 or a[0]>=meta['original_length_mm'])
        self.assertEqual(len(ports),4)


if __name__=='__main__':unittest.main()
