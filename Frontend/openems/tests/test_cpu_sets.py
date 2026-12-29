import os,unittest
from coupler.cpu import physical_cores


@unittest.skipUnless(os.name=='nt','Windows CPU sets')
class CPUPlacement(unittest.TestCase):
    def test_hybrid_classes_are_disjoint(self):
        performance=physical_cores('performance');efficiency=physical_cores('efficiency')
        if not performance or not efficiency:self.skipTest('No hybrid CPU classes')
        self.assertTrue(set(performance).isdisjoint(efficiency))
        self.assertEqual(len(performance),len(set(performance)))
        self.assertEqual(len(efficiency),len(set(efficiency)))
