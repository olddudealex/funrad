import copy
import math
import sys
import unittest
from pathlib import Path

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from blocks import SumBlock, IsolationBlock, MixerBlock, ADCBlock, RangeFFTBlock
from config import load_configuration, validate_configuration
from graph.node_graph import NodeGraph
from physics.signal import SignalState, SignalKind, power_to_amplitude
from blocks.signal_plots import signal_freq_plot
from uncertainty import evaluate


class LeakageTests(unittest.TestCase):
    def test_coherent_sum_and_cancellation(self):
        block = SumBlock()
        samples = np.full(128, power_to_amplitude(0.), dtype=np.complex64)
        first = SignalState(power_dbm=0., noise_floor_dbm=-100., samples=samples,
                            sample_rate_hz=1e6, beat_freq_hz=12000.)
        combined = block.process(dict(rf_in=first, add_in=first))['rf_out']
        np.testing.assert_allclose(combined.samples, 2*samples)
        self.assertAlmostEqual(combined.power_dbm, 20*math.log10(2), places=5)
        self.assertEqual(combined.desired_power_dbm, 0.)
        self.assertEqual(combined.beat_freq_hz, 12000.)
        self.assertAlmostEqual(combined.noise_floor_dbm, -100+10*math.log10(2))
        cancelled = block.process(dict(rf_in=first, add_in=first.copy(samples=-samples)))['rf_out']
        np.testing.assert_array_equal(cancelled.samples, np.zeros(128))
        block.params['add_enabled'] = False
        bypass = block.process(dict(rf_in=first, add_in=first))['rf_out']
        np.testing.assert_array_equal(bypass.samples, samples)
        self.assertEqual(bypass.power_dbm, first.power_dbm)

    def test_mismatched_time_grids_are_rejected(self):
        with self.assertRaises(ValueError):
            SumBlock().process(dict(rf_in=SignalState(sample_rate_hz=1e6),
                                    add_in=SignalState(sample_rate_hz=2e6)))

    def test_zero_delay_leakage_mixes_to_dc(self):
        phase = np.exp(1j*.001*np.arange(256)**2)
        signal = SignalState(power_dbm=-20., sample_rate_hz=1e6,
                             samples=(phase*power_to_amplitude(-20.)).astype(np.complex64))
        lo = signal.copy(power_dbm=0., samples=(phase*power_to_amplitude(0.)).astype(np.complex64))
        mixer = MixerBlock()
        mixed = mixer.process(dict(rf_in=signal, lo_in=lo))
        self.assertLess(np.std(mixed['I_out'].samples.real), 1e-6)
        self.assertLess(np.max(np.abs(mixed['Q_out'].samples)), 1e-6)

    def test_leakage_fft_preserves_clipped_sample_amplitude(self):
        fft = RangeFFTBlock()
        signal = SignalState(samples=np.full(1024, 2., dtype=np.complex64),
                             sample_rate_hz=3.5e6, voltage_dbv=80.,
                             desired_power_dbm=-100., kind=SignalKind.IF_IQ)
        plot = fft.get_plots(signal)['Range FFT']
        self.assertAlmostEqual(float(plot.y.max()), 20*math.log10(2.), places=6)
        self.assertAlmostEqual(float(signal_freq_plot(signal).y.max()), 20*math.log10(2.), places=6)

    def test_isolation_couples_signal_and_tx_noise_only(self):
        block = IsolationBlock()
        block.params['isolation_db'] = 35.
        samples = np.full(64, power_to_amplitude(1.), dtype=np.complex64)
        out = block.process(dict(rf_in=SignalState(power_dbm=1., noise_floor_dbm=-72., samples=samples)))['rf_out']
        self.assertAlmostEqual(out.power_dbm, -34.)
        np.testing.assert_allclose(np.abs(out.samples), power_to_amplitude(-34.), rtol=1e-5)
        # No second kT0B: the RX antenna block already provides the connector's thermal noise.
        self.assertAlmostEqual(out.noise_floor_dbm, -107.)

    def _document(self, isolation_db=None):
        document, _ = load_configuration(Path(__file__).resolve().parents[1]/'configs/FunRad.RevA.toyradar')
        if isolation_db is not None:
            next(b for b in document['blocks'] if b['id']=='tx_rx_leakage')['params']['isolation_db'] = isolation_db
        return document

    def test_saved_topology_is_connector_to_connector(self):
        document = self._document()
        validate_configuration(document)
        leakage = next(b for b in document['blocks'] if b['id']=='tx_rx_leakage')
        self.assertEqual(leakage['type'], 'IsolationBlock')
        self.assertEqual(leakage['params']['isolation_db'], 35.)
        active = evaluate(document)
        by_id = {row['block_id']:row for row in active['budget']}
        # Antenna gains must not add to the leakage: LNA input = TX connector - isolation.
        self.assertAlmostEqual(by_id['rx_sum']['total_level'], by_id['tx_coupler']['signal_level']-35., places=1)
        self.assertGreater(by_id['rx_sum']['total_level'], by_id['target']['signal_level']+40.)
        bypass_document = copy.deepcopy(document)
        next(b for b in bypass_document['blocks'] if b['id']=='rx_sum')['params']['add_enabled'] = False
        bypass = evaluate(bypass_document)
        # Leaked TX noise costs a little SNR, far below 1 dB at 35 dB isolation.
        self.assertLess(active['metrics']['snr_db'], bypass['metrics']['snr_db'])
        self.assertLess(bypass['metrics']['snr_db']-active['metrics']['snr_db'], .1)
        self.assertFalse(any(c['status']=='above maximum' for c in active['level_checks']))

    def test_budget_signal_and_snr_follow_the_target_not_the_leakage(self):
        document = self._document()
        bypass_document = copy.deepcopy(document)
        next(b for b in bypass_document['blocks'] if b['id']=='rx_sum')['params']['add_enabled'] = False
        active, bypass = evaluate(document), evaluate(bypass_document)
        clean = {row['block_id']:row for row in bypass['budget']}
        for row in active['budget']:
            reference = clean[row['block_id']]
            self.assertAlmostEqual(row['signal_level'], reference['signal_level'], places=6, msg=row['label'])
            self.assertAlmostEqual(row['snr_db'], row['signal_level']-row['noise_level'], places=6, msg=row['label'])
            self.assertLessEqual(row['snr_db'], reference['snr_db']+1e-6, msg=row['label'])
            self.assertIsNone(reference['total_level'])
        by_id = {row['block_id']:row for row in active['budget']}
        self.assertIsNone(by_id['rx_antenna']['total_level'])
        self.assertAlmostEqual(by_id['range_fft']['snr_db'], active['metrics']['snr_db'], places=6)
        # The combined level still drives the headroom.
        adc = by_id['adc']
        self.assertAlmostEqual(adc['headroom_db'], 20*math.log10(4.096/math.sqrt(2))-adc['total_level'], places=6)

    def test_poor_isolation_overloads_the_adc(self):
        document = self._document(15.)
        active = evaluate(document)
        self.assertFalse(active['metrics']['detectable'])
        self.assertTrue(any(c['status']=='above maximum' for c in active['level_checks']))
        graph = NodeGraph(); graph.from_dict(document); graph.run(strict=True)
        adc = graph.blocks['adc']; output = graph.get_last_signal('adc')['I_out']
        plot = adc.get_plot_data(output)
        np.testing.assert_array_equal(plot.y, output.samples[:len(plot.y)].real)
        self.assertTrue(np.any(np.abs(output.samples.real) > .95*adc.params['full_scale_pm_v']))


if __name__ == '__main__': unittest.main()
