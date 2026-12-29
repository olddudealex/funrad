import copy
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import load_configuration, validate_configuration, ConfigurationError
from uncertainty import evaluate, corner_envelope
from scenario import effective_configuration
from blocks.rx_path import ADCBlock
from blocks.dsp import RangeFFTBlock
from blocks.signal_plots import _compute_fft, window_statistics
from physics.signal import SignalState
from physics.noise import thermal_noise_dbm, friis_nf
from blocks.passive import _passive_noise_mw
from reporting import calculate_document, write_html_report, write_markdown_report


class ClosureTests(unittest.TestCase):
    def setUp(self):
        self.document, _ = load_configuration(ROOT / 'tests/fixtures/reference_reva.toyradar')
        for block in self.document['blocks']:
            for meta in block.get('parameter_metadata', {}).values():
                meta.pop('tolerance', None)

    def test_analytical_matches_waveform_all_reference_cases(self):
        for scenario in self.document['scenarios']:
            with self.subTest(scenario=scenario['id']):
                document = effective_configuration(self.document, scenario['id'])
                self.assertEqual(evaluate(document), evaluate(document, analytical=False))

    def test_asymmetric_gain_loss_corridor(self):
        for bid,key,minus,plus in [('tx_pa','gain_db',1,2), ('tx_attenuator','attenuation_db',.25,.5)]:
            block = next(b for b in self.document['blocks'] if b['id']==bid)
            block.setdefault('parameter_metadata',{}).setdefault(key,{})['tolerance'] = dict(minus=minus,plus=plus,status='provisional',source='test fixture')
        nominal = evaluate(self.document)
        env = corner_envelope(self.document, nominal)
        row = next(r for r in nominal['budget'] if r['block_id']=='tx_pa')
        self.assertEqual(env['corner_count'],4)
        self.assertAlmostEqual(env['budget']['tx_pa']['signal_level']['min'], row['signal_level']-1.5)
        self.assertAlmostEqual(env['budget']['tx_pa']['signal_level']['max'], row['signal_level']+2.25)

    def test_invalid_tolerances_rejected(self):
        block = next(b for b in self.document['blocks'] if b['id']=='tx_pa')
        for invalid in [-1, float('nan'), '1']:
            block.setdefault('parameter_metadata',{}).setdefault('gain_db',{})['tolerance'] = dict(minus=invalid,plus=1,status='provisional',source='fixture')
            with self.assertRaises(ConfigurationError):
                validate_configuration(self.document)

    def test_adc_noise_span_and_no_analytical_dead_zone(self):
        adc = ADCBlock()
        adc.params.update(bits=14, full_scale_pm_v=4.096, sample_rate_mhz=3.5)
        sig = SignalState(power_dbm=-100, noise_floor_dbm=-300, voltage_dbv=-100,
                          analytical_sample_count=300000, sample_rate_hz=300e6)
        out = adc.transform(sig)
        expected_noise = 20*math.log10((8.192/16384)/math.sqrt(12))
        self.assertAlmostEqual(out.voltage_dbv-out.snr_db,expected_noise,places=9)
        self.assertEqual(out.power_dbm,sig.power_dbm)
        self.assertEqual(out.analytical_sample_count,3500)

    def test_adc_signed_code_clipping(self):
        adc = ADCBlock()
        adc.params.update(bits=3, full_scale_pm_v=1.,sample_rate_mhz=1.)
        sig = SignalState(samples=np.array([-2,-1,0,.75,1,2],dtype=np.complex64), sample_rate_hz=1e6,voltage_dbv=0.)
        np.testing.assert_allclose(adc.transform(sig).samples.real,[-1,-1,0,.75,.75,.75])

    def test_coherent_tone_padding_does_not_change_amplitude(self):
        n=128
        signal=2*np.exp(2j*np.pi*8*np.arange(n)/n)
        for window in ['Rectangular','Hanning']:
            for fft_size in [128,512]:
                _, magnitude,used=_compute_fft(signal,fft_size,window,128000)
                self.assertEqual(used,n)
                self.assertAlmostEqual(magnitude.max(),2.,places=10)

    def test_window_white_noise_bin_prediction(self):
        rng=np.random.default_rng(55)
        n=128
        for window in ['Rectangular','Hanning']:
            noise=(rng.normal(size=(2500,n))+1j*rng.normal(size=(2500,n)))/math.sqrt(2)
            w=np.hanning(n) if window=='Hanning' else np.ones(n)
            measured=np.mean(np.abs(np.fft.fft(noise*w,axis=1)/w.sum())**2)
            cg,enbw=window_statistics(n,window)
            self.assertAlmostEqual(cg,w.mean())
            self.assertLess(abs(measured/(enbw/n)-1),.015)

    def test_acquisition_and_padding_are_distinct(self):
        fft=RangeFFTBlock()
        fft.params.update(nfft=4096,acquisition_start_us=100.,acquisition_duration_us=500.)
        sig=SignalState(analytical_sample_count=17500,sample_rate_hz=3.5e6,chirp_duration_s=.001)
        out=fft.process({'I_in':sig})['range_out']
        self.assertEqual(out.analytical_sample_count,1750)
        _,enbw=window_statistics(1750,'Hanning')
        self.assertAlmostEqual(out.noise_floor_dbm,sig.noise_floor_dbm-10*math.log10(1750/enbw))
        fft.params['acquisition_start_us']=1100.
        with self.assertRaises(ValueError): fft.process({'I_in':sig})

    def test_thermal_noise_passive_loss_and_friis(self):
        expected=10*math.log10(1.380649e-23*290*1e6/1e-3)
        self.assertAlmostEqual(thermal_noise_dbm(1e6),expected)
        self.assertAlmostEqual(10*math.log10(_passive_noise_mw(expected,3,1e6)),expected)
        self.assertAlmostEqual(friis_nf([3,1],[ -3,20]),4)

    def test_html_and_obsidian_share_result_identity(self):
        self.document['scenarios']=self.document['scenarios'][:1]
        self.document['design']['name']='<unsafe & name>'
        block = self.document['blocks'][0]
        block['source'] = 'REMOVED_BLOCK_REFERENCE'
        for rule in block.get('level_limits', {}).values():
            rule.update(source='REMOVED_LIMIT_SOURCE', conditions='REMOVED_CONDITIONS', note='REMOVED_LIMIT_NOTES')
        block.setdefault('parameter_metadata', {}).setdefault('power_dbm', {})['tolerance'] = dict(minus=.1, plus=.1)
        result=calculate_document(self.document)
        with tempfile.TemporaryDirectory() as temp:
            html=Path(temp)/'report.html'
            markdown=Path(temp)/'report.md'
            write_html_report(self.document,result,html)
            write_markdown_report(self.document,result,markdown,html)
            page=html.read_text(encoding='utf-8')
            self.assertIn('&lt;unsafe &amp; name&gt;',page)
            self.assertIn('Plotly.newPlot',page)
            self.assertNotIn('<script src=',page)
            self.assertIn(result['source_configuration_sha256'],page)
            self.assertIn(result['source_configuration_sha256'],markdown.read_text(encoding='utf-8'))
            self.assertTrue(html.with_suffix('.png').is_file())
            for token in ('REMOVED_BLOCK_REFERENCE', 'REMOVED_LIMIT_SOURCE', 'REMOVED_CONDITIONS', 'REMOVED_LIMIT_NOTES'):
                self.assertNotIn(token, page)
                self.assertNotIn(token, markdown.read_text(encoding='utf-8'))
            self.assertNotIn('limit-details', page)
            self.assertNotIn('<th>Evidence</th>', page)
            self.assertNotIn('<th>Source</th>', page)


class GoldenReferenceTests(unittest.TestCase):
    def test_current_reference_checkpoints(self):
        document,_=load_configuration(ROOT/'tests/fixtures/reference_reva.toyradar')
        fixture=json.loads((ROOT/'tests/fixtures/golden_reva.json').read_text(encoding='utf-8'))
        self.assertEqual(set(fixture['cases']),{c['id'] for c in document['scenarios']})
        for case in document['scenarios']:
            actual=evaluate(effective_configuration(document,case['id']))
            expected=fixture['cases'][case['id']]
            for key,value in expected['metrics'].items():
                with self.subTest(case=case['id'],metric=key):
                    self.assertAlmostEqual(actual['metrics'][key],value,delta=max(1e-8,abs(value)*1e-12))
            for row in actual['budget']:
                for key,value in expected['checkpoints'][row['block_id']].items():
                    with self.subTest(case=case['id'],block=row['block_id'],metric=key):
                        self.assertAlmostEqual(row[key],value,places=8)

    def test_radar_antenna_and_lna_against_independent_equations(self):
        from physics.radar_equation import received_power_dbm, C_LIGHT
        from blocks.rx_path import LNABlock
        from blocks.passive import AntennaBlock
        from blocks.target import TargetBlock
        pt=2.;gt=12.;gr=12.;distance=45.;frequency=5.8e9
        expected_w=10**((pt-30)/10)*10**(gt/10)*10**(gr/10)*(C_LIGHT/frequency)**2/((4*math.pi)**3*distance**4)
        self.assertAlmostEqual(received_power_dbm(pt,gt,gr,0,distance,frequency),10*math.log10(expected_w/1e-3))
        tx=AntennaBlock();tx.params.update(gain_dbi=gt,direction='TX')
        target=TargetBlock();target.params.update(distance_m=distance,rcs_dbsm=0.)
        rx=AntennaBlock();rx.params.update(gain_dbi=gr,direction='RX')
        sig=SignalState(power_dbm=pt,noise_floor_dbm=-300,center_freq_hz=frequency,bandwidth_hz=1e6)
        out=rx.transform(target.process({'tx_in':tx.transform(sig)})['rx_out'])
        self.assertAlmostEqual(out.power_dbm,10*math.log10(expected_w/1e-3))
        self.assertAlmostEqual(out.noise_floor_dbm,thermal_noise_dbm(1e6),places=9)
        lna=LNABlock();lna.params.update(gain_db=17.9,nf_db=.66)
        amplified=lna.transform(out)
        self.assertAlmostEqual(amplified.noise_floor_dbm,thermal_noise_dbm(1e6)+17.9+.66,places=9)

    def test_observed_range_resolution_and_velocity(self):
        document,_=load_configuration(ROOT/'tests/fixtures/reference_reva.toyradar')
        actual=evaluate(document)['metrics']
        observed_bw=150e9*(1024/3.5e6)
        self.assertAlmostEqual(actual['range_resolution_m'],299792458/(2*observed_bw))
        self.assertAlmostEqual(actual['max_doppler_velocity_ms'],299792458/(4*5.8e9*.001))
        next(b for b in document['blocks'] if b['id']=='pll_vco')['params']['waveform']='Triangular'
        self.assertAlmostEqual(evaluate(document)['metrics']['max_doppler_velocity_ms'],actual['max_doppler_velocity_ms']/2)

if __name__=='__main__': unittest.main()
