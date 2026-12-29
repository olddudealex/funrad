"""Absorber comparison must preserve copper, mesh, losses and readout."""
import unittest
import numpy as np
from coupler.model import build


class RadiationControl(unittest.TestCase):
    def test_only_outer_radiation_type_changes(self):
        f1,c1,p1,m1=build(mesh_profile='optimized',pulse_bandwidth_ghz=3,environment='open')
        f2,c2,p2,m2=build(mesh_profile='optimized',pulse_bandwidth_ghz=3,environment='mur')
        self.assertEqual(m2['boundaries'],['PML_8','PML_8','MUR','MUR','PEC','MUR'])
        for key in ['er','dielectric_conductivity_S_per_m','outline_sha256','grid','ports','current_probe_z_mm']:
            self.assertEqual(m1[key],m2[key])
        for a,b in zip(p1,p2):
            for name in a.I_filenames:
                aa=c1.GetPropertiesByName(name)[0].GetAllPrimitives()[0]
                bb=c2.GetPropertiesByName(name)[0].GetAllPrimitives()[0]
                np.testing.assert_array_equal(aa.GetStart(),bb.GetStart())
                np.testing.assert_array_equal(aa.GetStop(),bb.GetStop())


if __name__=='__main__':unittest.main()
