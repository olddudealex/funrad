import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import load_configuration, migrate_configuration, validate_configuration, ConfigurationError
from uncertainty import evaluate


class AppEditingTests(unittest.TestCase):
    def setUp(self):
        self.doc, _ = load_configuration(Path(__file__).resolve().parents[1] / 'tests/fixtures/reference_reva.toyradar')
        for b in self.doc['blocks']:
            for meta in b.get('parameter_metadata', {}).values(): meta.pop('tolerance', None)

    def test_each_fft_uses_its_own_threshold(self):
        fft = next(b for b in self.doc['blocks'] if b['type']=='RangeFFTBlock')
        fft['params']['snr_min_db'] = 10.
        other = copy.deepcopy(fft); other.update(id='fft_high', name='Strict detector'); other['params']['snr_min_db'] = 100.
        self.doc['blocks'].append(other)
        self.doc['connections'].extend([dict(c, dst_block='fft_high') for c in list(self.doc['connections']) if c['dst_block']==fft['id']])
        run = evaluate(self.doc)
        self.assertTrue(run['fft_metrics'][fft['id']]['detectable'])
        self.assertFalse(run['fft_metrics']['fft_high']['detectable'])
        self.doc['analyses']['selected_fft_id'] = 'fft_high'
        self.assertFalse(evaluate(self.doc)['metrics']['detectable'])

    def test_legacy_settings_migrate_without_losing_notes(self):
        fft = next(b for b in self.doc['blocks'] if b['type']=='RangeFFTBlock'); fft['params'].pop('snr_min_db')
        src = next(b for b in self.doc['blocks'] if b['type']=='PLLChirpBlock'); src['params'].pop('reset_idle_ms')
        src['parameter_metadata']['power_dbm'] = {'status':'open', 'note':'bias needs checking'}
        self.doc['analyses'].update(snr_min_db=17., reset_idle_s=.0002)
        migrated,_ = migrate_configuration(self.doc)
        fft = next(b for b in migrated['blocks'] if b['type']=='RangeFFTBlock')
        src = next(b for b in migrated['blocks'] if b['type']=='PLLChirpBlock')
        self.assertEqual(fft['params']['snr_min_db'],17.)
        self.assertAlmostEqual(src['params']['reset_idle_ms'],.2)
        self.assertIn('bias needs checking',src['note'])
        validate_configuration(migrated)
        before=evaluate(migrated)['metrics']['max_doppler_velocity_ms']
        src['params']['reset_idle_ms']=0.
        self.assertGreater(evaluate(migrated)['metrics']['max_doppler_velocity_ms'], before)

    def test_unconnected_branch_limit_does_not_invalidate_fft(self):
        branch = next(b for b in self.doc['blocks'] if b['id']=='lo_split_b')
        branch['level_limits']['out2']['min'] = 20.
        self.assertTrue(evaluate(self.doc)['metrics']['detectable'])

    def test_unversioned_idle_is_not_overwritten_by_default(self):
        self.doc['schema_version'] = 0
        src = next(b for b in self.doc['blocks'] if b['type']=='PLLChirpBlock')
        src['params'].pop('reset_idle_ms')
        self.doc['analyses']['reset_idle_s'] = .0004
        migrated, _ = migrate_configuration(self.doc)
        src = next(b for b in migrated['blocks'] if b['type']=='PLLChirpBlock')
        self.assertAlmostEqual(src['params']['reset_idle_ms'], .4)

    def test_invalid_summary_output_is_rejected(self):
        self.doc['analyses']['selected_fft_id']='target'
        with self.assertRaises(ConfigurationError): validate_configuration(self.doc)

    def test_numeric_tolerances_need_no_source_or_evidence(self):
        block = next(b for b in self.doc['blocks'] if b['id']=='rx_lna')
        tolerance = dict(minus=.5, plus=.5)
        block['parameter_metadata']['gain_db']['tolerance'] = tolerance
        validate_configuration(self.doc)
        numeric = evaluate(self.doc)['metrics']
        tolerance.update(source='Legacy reference', status='datasheet')
        validate_configuration(self.doc)
        self.assertEqual(numeric, evaluate(self.doc)['metrics'])


if __name__=='__main__': unittest.main()
