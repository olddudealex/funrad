from __future__ import annotations
import math
import numpy as np

from .base import Block, Port
from .signal_plots import signal_time_plot, signal_freq_plot
from physics.signal import SignalState


class SumBlock(Block):
    """Ideal RF voltage summation; rf_in is the wanted signal reference."""
    display_name = 'RF Sum'
    category = 'Scene'
    model_help = (
        'Ideal RF voltage sum: rf_out = rf_in + add_in.\n'
        'rf_in is the desired echo; add_in is interference/leakage.\n'
        'Disable Include added signal to compare against the echo alone.\n'
        'No combiner insertion loss or power division is applied.\n'
        'Waveforms add coherently on the same time grid. Analytical levels\n'
        'use phase-averaged powers; noise powers add independently.\n'
        'A direct copy of the TX chirp has zero path delay and mixes to DC.\n'
        'Target SNR follows rf_in, while stage limits check the combined level.'
    )

    def _setup_ports(self):
        self.ports = [Port('rf_in', 'input', 'rf'),
                      Port('add_in', 'input', 'rf', required=False),
                      Port('rf_out', 'output', 'rf')]

    def _setup_params(self):
        self.params = {'add_enabled': True}
        self.param_labels = {'add_enabled': 'Include added signal'}

    def process(self, inputs):
        signal = inputs.get('rf_in')
        if signal is None:
            raise ValueError('RF Sum needs a signal at rf_in.')
        added = inputs.get('add_in')
        if added is None or not self.params['add_enabled']:
            return {'rf_out': signal.copy()}
        for field in ('sample_rate_hz', 'center_freq_hz', 'chirp_duration_s',
                      'sweep_rate_hz_per_s', 'chirp_bandwidth_hz'):
            if not math.isclose(getattr(signal, field), getattr(added, field), rel_tol=1e-9, abs_tol=1e-9):
                raise ValueError(f'RF Sum inputs must share {field}.')
        if len(signal.samples) != len(added.samples):
            raise ValueError('RF Sum inputs must have the same sample count.')
        samples = (signal.samples + added.samples).astype(np.complex64)
        power_mw = 10**(signal.power_dbm / 10) + 10**(added.power_dbm / 10)
        if len(samples):
            power_mw = float(np.mean(np.abs(samples.astype(np.complex128))**2)) / .05
        noise_mw = 10**(signal.noise_floor_dbm / 10) + 10**(added.noise_floor_dbm / 10)
        desired = signal.desired_power_dbm if math.isfinite(signal.desired_power_dbm) else signal.power_dbm
        return {'rf_out': signal.copy(
            samples=samples, power_dbm=10*math.log10(max(power_mw, 1e-30)),
            noise_floor_dbm=10*math.log10(max(noise_mw, 1e-30)),
            desired_power_dbm=desired)}

    def get_plots(self, signal):
        return {'Time domain': signal_time_plot(signal),
                'Frequency domain': signal_freq_plot(signal)}
