from __future__ import annotations
import math
import numpy as np

from physics.signal import SignalState, SignalKind
from .base import Block, Port, PlotData
from .signal_plots import _compute_fft, window_statistics


class RangeFFTBlock(Block):
    """Range FFT: computes the N-point FFT of the beat signal.

    Selects the configured first-ramp acquisition interval and updates
    noise_floor_dbm to the per-bin level, which makes
    compute_metrics() report the correct post-FFT SNR automatically.

    The FFT result is computed on demand for the plot only.
    """

    display_name = "Range FFT"
    category = "DSP"
    model_help = (
        "Range FFT uses one ramp only. Acquisition duration 0 means the remaining ramp.\n"
        "Start excludes initial settling samples; timing is a provisional design input.\n"
        "N_used = min(FFT length, acquired samples). Zero padding adds no SNR.\n"
        "Window coherent gain and ENBW use the actual finite window.\n"
        "Per-bin noise = integrated sampled noise * ENBW_bins / N_used.\n"
        "This assumes white uncorrelated sampled noise; colored IF noise needs PSD integration.\n"
        "Physical range resolution uses the actually observed sweep bandwidth."
    )

    def _setup_ports(self):
        self.ports = [
            Port("I_in",     "input",  "if"),
            Port("Q_in",     "input",  "if", required=False),
            Port("range_out","output", "if"),
        ]

    def _setup_params(self):
        self.params = {
            "snr_min_db": 10.0,
            "window": "Hanning",
            "nfft": 1024,
            "acquisition_start_us": 0.0,
            "acquisition_duration_us": 0.0,
        }
        self.param_labels["snr_min_db"] = "Detection SNR threshold (dB)"
        self.param_options = {"window": ["Hanning", "Rectangular"]}

    def observation(self, sig: SignalState) -> tuple[int, int]:
        fs = sig.sample_rate_hz
        start = int(round(self.params["acquisition_start_us"] * 1e-6 * fs))
        ramp_samples = int(math.floor(sig.chirp_duration_s * fs + 1e-9))
        available = min(len(sig.samples) or sig.analytical_sample_count, ramp_samples)
        duration = self.params["acquisition_duration_us"]
        count = available - start
        if duration > 0:
            count = min(count, int(math.floor(duration * 1e-6 * fs + 1e-9)))
        count = min(count, int(self.params["nfft"]))
        if start < 0 or count < 1:
            raise ValueError("Acquisition interval has no samples inside the first ramp.")
        return start, count

    def process(self, inputs: dict[str, SignalState]) -> dict[str, SignalState]:
        I_sig = inputs.get("I_in", SignalState())
        Q_sig = inputs.get("Q_in")

        if Q_sig is not None and (len(Q_sig.samples) or Q_sig.analytical_sample_count):
            # Combine I+Q into complex; restore combined power/noise (+3 dB each)
            combined = (I_sig.samples.real + 1j * Q_sig.samples.real).astype(np.complex64)
            iq_vdbv = (I_sig.voltage_dbv + 10 * math.log10(2.0)
                       if math.isfinite(I_sig.voltage_dbv) else float('nan'))
            sig = I_sig.copy(
                samples=combined,
                power_dbm=I_sig.power_dbm + 10 * math.log10(2.0),
                noise_floor_dbm=I_sig.noise_floor_dbm + 10 * math.log10(2.0),
                kind=SignalKind.IF_IQ,
                voltage_dbv=iq_vdbv,
            )
        else:
            sig = I_sig

        if not (len(sig.samples) or sig.analytical_sample_count):
            return {"range_out": sig}

        start, n_used = self.observation(sig)
        _, enbw = window_statistics(n_used, self.params["window"])
        fft_gain_db = 10.0 * math.log10(n_used / enbw)
        per_bin_noise = sig.noise_floor_dbm - fft_gain_db
        return {"range_out": sig.copy(
            noise_floor_dbm=per_bin_noise,
            samples=sig.samples[start:start+n_used],
            analytical_sample_count=n_used if sig.analytical_sample_count else 0,
        )}

    # ------------------------------------------------------------------
    # Plots
    # ------------------------------------------------------------------

    def get_plots(self, sig: SignalState) -> dict[str, PlotData]:
        if not len(sig.samples):
            return {}

        nfft   = max(1, int(self.params["nfft"]))
        window = self.params["window"]
        fs     = sig.sample_rate_hz if sig.sample_rate_hz > 0 else sig.bandwidth_hz

        freqs_khz, mag, n_used = _compute_fft(sig.samples, nfft, window, fs)
        power_db   = 20.0 * np.log10(mag + 1e-12)

        fft_gain_db   = 10.0 * math.log10(n_used / window_statistics(n_used, window)[1])
        per_bin_noise = sig.noise_floor_dbm
        snr_fft       = sig.power_dbm - per_bin_noise

        is_if     = math.isfinite(sig.voltage_dbv)
        ref       = sig.voltage_dbv if is_if else sig.power_dbm
        noise_val = (sig.voltage_dbv - snr_fft) if is_if else per_bin_noise
        y_lbl     = "Voltage (dBV)" if is_if else "Power (dBm)"

        pad    = nfft - n_used
        n_note = f"{n_used}+{pad}z/{nfft}" if pad > 0 else f"{n_used}/{nfft}"
        title  = (f"Range FFT  f_beat={sig.beat_freq_hz/1e3:.1f} kHz"
                  f"  N={n_note}  win={window}"
                  f"  gain={fft_gain_db:.0f} dB  SNR={snr_fft:.1f} dB")

        power_norm = power_db - power_db.max() + ref
        if math.isfinite(sig.desired_power_dbm):
            # A composite waveform may have clipped at the ADC. Its spectrum
            # must retain actual sample amplitudes, not the pre-clipping level.
            power_norm = power_db if is_if else power_db + 10*math.log10(1000/50)
            title = (f"Range FFT  target beat={sig.beat_freq_hz/1e3:.1f} kHz"
                     f"  N={n_note}  win={window}"
                     f"  target SNR={sig.desired_snr_db:.1f} dB (linear estimate)")
        noise = np.full_like(freqs_khz, noise_val)
        plot  = PlotData(
            title=title,
            x_label="Frequency (kHz)",
            y_label=y_lbl,
            x=freqs_khz,
            y=power_norm,
            extra_series=[("Noise floor (per bin)", freqs_khz, noise)],
        )
        return {"Range FFT": plot}
