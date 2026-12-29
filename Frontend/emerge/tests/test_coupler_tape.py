"""Checks of the Kapton tape prediction used in step 2 of the coupler report."""
import unittest
import numpy as np
from reports.coupler_core import raw_ratio
from reports.coupler_tape import db, evaluate, measured, simulated, through_vna


class Tape(unittest.TestCase):
    def test_model_without_tape_gives_the_measured_directivity(self):
        for board, m in measured().items():
            f, ratio, _ = raw_ratio(board)
            self.assertLess(abs(through_vna(m['core'], m)[1]+db(ratio[np.argmin(abs(f-5.8)), 0])), .6)

    def test_change_of_leakage_does_not_depend_on_the_mesh(self):
        for case in ('left', 'combs', 'combs_bridged'):
            a, b = [simulated(case, m)[0][3, 0]-simulated('none', m)[0][3, 0] for m in ('comb_coarse', 'comb')]
            self.assertLess(abs(a-b), .12*abs(b), case)

    def test_change_is_far_above_repeatability(self):
        for rows in evaluate('comb')['boards'].values():
            for case in ('left', 'combs', 'combs_bridged'):
                self.assertGreater(rows[case]['file_S41_change'], 5*.003, case)      # .003: S41 after reconnecting, 13 December


if __name__ == '__main__':
    unittest.main()
