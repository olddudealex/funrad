"""Checks of the copper roughness model used in Coupon report 14."""
import unittest
import numpy as np
from coupon_10mm.report_roughness import emerge_lines, imitate, line, C0, DB_CM, F0
from coupon_10mm.report_roughness_coupler import summary
from coupon_10mm.roughness import COPPER, nickel_on_copper, normalised, skin_depth, surface_impedance, thesis_fit


class Roughness(unittest.TestCase):
    def test_smooth_copper_is_the_usual_skin_effect(self):
        self.assertAlmostEqual(surface_impedance(F0, 0)*COPPER*skin_depth(F0), 1+1j)
        self.assertAlmostEqual(nickel_on_copper(F0, thickness=0)*COPPER*skin_depth(F0), 1+1j)

    def test_resistance_follows_the_thesis_fit(self):
        for ratio in (.5, 1, 2, 3):
            self.assertLess(abs(normalised(ratio).real/thesis_fit(ratio)-1), .03)

    def test_line_model_agrees_with_emerge(self):
        cases = emerge_lines()
        for name, rq, nickel in (('smooth 4.5', 0, False), ('smooth ENIG', 0, True),
                                 ('foil 2.8/0.6', 2.8e-6, False), ('foil 2.8/0.6 ENIG', 2.8e-6, True)):
            g = line(np.array([F0]), 4.5, .02, rq, nickel)[0][0]
            self.assertLess(abs((g.imag*C0/(2*np.pi*F0))**2/cases[name]['eps_eff']-1), .012, name)
            self.assertLess(abs(g.real*DB_CM/cases[name]['loss_dB_cm']-1), .08, name)

    def test_smooth_copper_with_higher_dk_copies_rough_copper(self):
        case = imitate(np.linspace(.1, 6.3, 32)*1e9, 2.8e-6)
        self.assertGreater(case['copy'][0], 4.6)
        self.assertLess(case['left_dB'], .02)
        self.assertLess(case['left_deg'], .1)
        self.assertGreater(case['Z0_rough']-case['Z0_copy'], 1.5)

    def test_higher_dk_does_not_replace_nickel_in_the_coupler(self):
        result = summary()
        a, b = result['track']['smooth4.753'], result['track']['rough4.5']
        self.assertLess(abs(a['eps_eff']/b['eps_eff']-1), .001)            # fair pair: the same delay on a plain track
        change = [np.array(m['S41_difference']) for m in result['mesh_check'].values()]
        for c in change:                                                   # the same on all three meshes
            self.assertLess(np.linalg.norm(c-change[-1]), .05*np.linalg.norm(change[-1]))
        self.assertGreater(np.linalg.norm(change[-1]), .015)


if __name__ == '__main__':
    unittest.main()
