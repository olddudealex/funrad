"""The probe must enclose the entire actual finite-thickness conductor."""
import unittest
from coupler.model import build,COPPER


class CurrentContours(unittest.TestCase):
    def test_encloses_both_metal_surfaces_and_edges(self):
        for geometry in ['line','comb']:
            _,csx,ports,meta=build(mesh_profile='optimized',pulse_bandwidth_ghz=3,geometry=geometry)
            for port,info in zip(ports,meta['ports']):
                for name in port.I_filenames:
                    box=csx.GetPropertiesByName(name)[0].GetAllPrimitives()[0]
                    a,b=box.GetStart(),box.GetStop()
                    self.assertLess(a[2],0);self.assertGreater(b[2],COPPER)
                    self.assertLess(a[1],info['y_mm']-.185)
                    self.assertGreater(b[1],info['y_mm']+.185)
                    old=csx.GetPropertiesByName('legacy_'+name)[0].GetAllPrimitives()[0]
                    self.assertEqual(old.GetStart()[2],0);self.assertEqual(old.GetStop()[2],0)
                    self.assertAlmostEqual(a[0],b[0])


if __name__=='__main__':unittest.main()
