import math
import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from limit_plots import budget_limit_overlays

class LimitPlotTests(unittest.TestCase):
    def test_adjacent_limits_keep_owners_and_convert_peak(self):
        doc={'blocks':[{'id':'a'},{'id':'b'}],'connections':[{'src_block':'a','src_port':'I_out','dst_block':'b','dst_port':'I_in'}]}
        checks=[dict(id='a.I_out.configured',block='A',port='I_out',unit='V_rms',minimum=None,maximum=1.,origin='configured'),dict(id='b.I_in.configured',block='B',port='I_in',unit='V_peak',minimum=None,maximum=math.sqrt(2),origin='configured')]
        rows=[dict(block_id='a',port='I_out',unit='dBV')]
        overlays=budget_limit_overlays(doc,checks,rows)
        self.assertEqual(len(overlays),2)
        self.assertEqual([o['side'] for o in overlays],['Output','Input'])
        self.assertNotEqual(overlays[0]['x'],overlays[1]['x'])
        for o in overlays:self.assertAlmostEqual(o['y'],0)
    def test_other_ports_and_zero_voltage_are_not_misplaced(self):
        doc={'blocks':[{'id':'a'}],'connections':[]}
        checks=[dict(id='a.Q_out.configured',block='A',port='Q_out',unit='V_rms',minimum=0,maximum=1.,origin='configured')]
        self.assertEqual(budget_limit_overlays(doc,checks,[dict(block_id='a',port='I_out',unit='dBV')]),[])
        overlays=budget_limit_overlays(doc,checks,[dict(block_id='a',port='Q_out',unit='dBV')])
        self.assertEqual(len(overlays),1)
        self.assertEqual(overlays[0]['bound'],'max')

if __name__=='__main__':unittest.main()
