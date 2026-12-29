import copy
import math
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from config import load_configuration,validate_configuration,ConfigurationError
from uncertainty import evaluate,corner_envelope
from scenario import effective_configuration,ConfigurationSession
from graph.node_graph import NodeGraph
from level_limits import check_level
from physics.signal import SignalState
from blocks.rx_path import ADCBlock

class LevelLimitsTests(unittest.TestCase):
    def setUp(self):
        self.doc,_=load_configuration(ROOT/'tests/fixtures/reference_reva.toyradar')
        self.doc=effective_configuration(self.doc,'far_plus10dbsm')
        for b in self.doc['blocks']:
            for m in b.get('parameter_metadata',{}).values(): m.pop('tolerance',None)
    def block(self,name): return next(b for b in self.doc['blocks'] if b['id']==name)
    def test_threshold_restores_range_and_can_be_disabled(self):
        on=evaluate(self.doc)['metrics']
        self.assertAlmostEqual(on['max_range_m'],85.2239096141,places=7)
        self.block('target')['params']['distance_m']=86.
        beyond=evaluate(self.doc)['metrics']
        self.assertFalse(beyond['detectable'])
        self.assertTrue(math.isfinite(beyond['snr_db']))
        self.block('adc')['params']['minimum_signal_lsb']=0.
        off=evaluate(self.doc)['metrics']
        self.assertTrue(off['detectable'])
        self.assertIsNone(off['adc_limit_range_m'])
        self.assertAlmostEqual(off['max_range_m'],off['snr_limit_range_m'])
    def test_mixed_corner_detection_keeps_finite_corridor(self):
        self.block('rx_lna')['parameter_metadata']['gain_db']['tolerance']=dict(minus=1.,plus=1.,status='provisional',source='fixture')
        nominal=evaluate(self.doc);env=corner_envelope(self.doc,nominal)
        self.assertEqual(env['detection'],{'passed':1,'evaluated':2})
        self.assertGreater(env['metrics']['snr_db']['min'],20)
        self.assertLess(env['metrics']['adc_margin_db']['min'],0)
        self.assertGreater(env['metrics']['adc_margin_db']['max'],0)
    def test_rms_peak_conversion_and_boundaries(self):
        adc=ADCBlock('adc');sig=SignalState(voltage_dbv=20*math.log10(.1))
        check=check_level(adc,'I_in',sig,{'unit':'V_peak','max':.1*math.sqrt(2)})
        self.assertEqual(check['status'],'pass')
        self.assertAlmostEqual(check['upper_margin'],0)
        self.assertEqual(check_level(adc,'I_in',sig,{'unit':'V_rms','min':.2})['status'],'below minimum')
    def test_rf_input_and_output_limits(self):
        self.block('rx_lna')['level_limits']={'rf_in':{'unit':'dBm','min':-200},'rf_out':{'unit':'dBm','max':-200}}
        result=evaluate(self.doc)
        self.assertFalse(result['metrics']['detectable'])
        checks={c['id']:c for c in result['level_checks']}
        self.assertEqual(checks['rx_lna.rf_in.configured']['status'],'pass')
        self.assertEqual(checks['rx_lna.rf_out.configured']['status'],'above maximum')
    def test_invalid_limits_rejected(self):
        for rules in [{'bad':{'unit':'dBm','min':0}}, {'rf_in':{'unit':'V_rms','max':1}}, {'rf_in':{'unit':'dBm','min':2,'max':1}}, {'rf_in':{'unit':'dBm','min':float('nan')}}]:
            self.block('rx_lna')['level_limits']=rules
            with self.assertRaises(ConfigurationError): validate_configuration(self.doc)
    def test_limits_survive_graph_and_scenario_sync(self):
        self.block('adc')['level_limits']={'I_in':{'unit':'V_peak','max':4.}}
        graph=NodeGraph();graph.from_dict(self.doc)
        session=ConfigurationSession(self.doc);session.select('far_plus10dbsm')
        session.sync_graph_structure(graph.to_dict())
        self.assertEqual(next(b for b in session.document['blocks'] if b['id']=='adc')['level_limits'],self.block('adc')['level_limits'])
    def test_datasheet_limits_and_evidence_are_reported(self):
        run=evaluate(self.doc)
        checks={c['id']:c for c in run['level_checks']}
        lo=[c for c in checks.values() if c['id'].startswith(('lo_split_a.', 'lo_split_b.'))]
        self.assertEqual(len(lo),4)
        for c in lo:
            self.assertEqual((c['minimum'],c['maximum']),(-6.,6.))
            self.assertEqual(c['status'],'pass')
            self.assertIn('ADL5380.pdf',c['source'])
        self.assertEqual(checks['if_fda.I_out.configured']['maximum'],4.54)
        self.assertIn('1 kohm',checks['if_fda.I_out.configured']['conditions'])
        self.assertEqual(checks['iq_demodulator.rf_in.configured']['maximum'],8.2)
        self.assertEqual(checks['tx_attenuator.rf_in.configured']['maximum'],23.)
        self.assertIn('conditional',checks['lo_level_trim.rf_out.configured']['evidence'])
        self.assertEqual(checks['lo_level_trim.rf_out.configured']['status'],'pass')

    def test_non_adc_operating_violation_changes_detection(self):
        self.block('iq_demodulator')['level_limits']['lo_in']['min']=10.
        run=evaluate(self.doc)
        self.assertFalse(run['metrics']['detectable'])
        failed=next(c for c in run['level_checks'] if c['id']=='iq_demodulator.lo_in.configured')
        self.assertEqual(failed['status'],'below minimum')
        self.assertTrue(math.isfinite(run['metrics']['snr_db']))

    def test_threshold_increase_reduces_range(self):
        first=evaluate(self.doc)['metrics']['max_range_m']
        self.block('adc')['params']['minimum_signal_lsb']=2.
        self.assertAlmostEqual(evaluate(self.doc)['metrics']['max_range_m'],first/2)

if __name__=='__main__': unittest.main()
