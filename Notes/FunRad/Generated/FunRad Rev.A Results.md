# FunRad Rev.A — Generated Results

> [!warning] Generated file
> Do not edit this page manually. Regenerate it from the executable `.toyradar` configuration.

- Engine version: `1.5`
- Configuration SHA-256: `b8257030869fb57c411b811b20648a26a5cc0603fc6e1101b8e749ebab18394e`
[Open interactive HTML report](FunRad%20Rev.A%20Results.html)

![Tolerance overview](FunRad%20Rev.A%20Results.png)

- Detection threshold is configured on each Range FFT block.

## Configuration

| Block | Part | Parameter | Value |
| --- | --- | --- | ---: |
| PLL/VCO | LMX2491 + HMC431 | Waveform | Sawtooth |
|  |  | Center Frequency (GHz) | 5.8 GHz |
|  |  | Bandwidth (MHz) | 150 MHz |
|  |  | Chirp Duration (ms) | 1 ms |
|  |  | Inter-chirp idle (ms) | 0 ms |
|  |  | Simulation Time (ms) | 5 ms |
|  |  | Power (dBm) | 2 dBm |
|  |  | Phase Noise (dBc/Hz) | -90 dBc/Hz |
| PLL Split | Planar Wilkinson | Insertion Loss (dB) | 0.3 dB |
| TX/LO Split | Planar Wilkinson | Insertion Loss (dB) | 0.3 dB |
| TX Atten. | PE43711B-Z | Attenuation (dB) | 10 dB |
| TX PA | QPA9127 | Gain (dB) | 19 dB |
|  |  | Noise Figure (dB) | 1.4 dB |
| TX Output Atten. | 22 / 300 / 300 ohm, 0402 | Attenuation (dB) | 3.3 dB |
| TX Coupler |  | Coupling (dB) | 20 dB |
|  |  | Through Loss (dB) | 0.5 dB |
| TX Ant. | Custom Rev.A | Gain (dBi) | 12 dBi |
|  |  | Direction | TX |
| Target |  | Distance (m) | 45 m |
|  |  | RCS (dBsm) | 0 dBsm |
| LO Input Atten. | 22 / 300 / 300 ohm, 0402 | Attenuation (dB) | 3.3 dB |
| LO Amplifier | QPA9127 | Gain (dB) | 19 dB |
|  |  | Noise Figure (dB) | 1.4 dB |
| LO Output Atten. | 22 / 300 / 300 ohm, 0402 | Attenuation (dB) | 3.3 dB |
| RX Ant. | Custom Rev.A | Gain (dBi) | 12 dBi |
|  |  | Direction | RX |
| RX LNA | QPL9504 | Gain (dB) | 17.9 dB |
|  |  | Noise Figure (dB) | 0.66 dB |
| I/Q Demod. | ADL5380 | Voltage Gain (dB) | 5.8 dB |
|  |  | Noise Figure (dB) | 15.5 dB |
|  |  | Mode | downconvert |
| IF Filter | TBD | Cutoff (Hz) | 1e+06 Hz |
|  |  | Order | 4 |
|  |  | Insertion Loss (dB) | 1 dB |
| IF FDA | THS4551 | Gain (dB) | 20 dB |
|  |  | Added Output Noise (dBV) | -87.74 dBV |
| AA Filter | TBD | Cutoff (Hz) | 1e+06 Hz |
|  |  | Order | 4 |
|  |  | Insertion Loss (dB) | 1 dB |
| ADC | TBD | Minimum signal (LSB RMS; 0=off) | 0.5 |
|  |  | Bits | 14 bit |
|  |  | Sample Rate (MHz) | 3.5 MHz |
|  |  | Full Scale ±V (V peak) | 4.096 V peak |
| Range FFT |  | Detection SNR threshold (dB) | 10 dB |
|  |  | Window | Hanning |
|  |  | FFT Length | 1024 |
|  |  | Acquisition Start (µs) | 0 µs |
|  |  | Acquisition Duration (µs) | 0 µs |
| LO split 1:2 | Planar Wilkinson | Insertion Loss (dB) | 0.3 dB |
| LO outputs 1/2 | Planar Wilkinson | Insertion Loss (dB) | 0.3 dB |
| LO outputs 3/4 | Planar Wilkinson | Insertion Loss (dB) | 0.3 dB |
| TX-RX Isolation |  | Isolation, connector to connector (dB) | 35 dB |
| RX Sum |  | Include added signal | True |

## Scenario summary

| Scenario | Range (m) | RCS (dBsm) | TX attenuation (dB) | SNR (dB) | Maximum range (m) | Range resolution (m) | Beat frequency (kHz) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Close target, 0 dBsm | 1 | 0 | 27 | 81.548 | 17.4 | 3.416 | 1.001 |
| Far target, +10 dBsm | 75 | 10 | 10 | 33.552 | 82.331 | 3.416 | 75.052 |

## Open definitions

- **Hardware qualification** — Gain/loss tolerances and typical operating screens require validation at actual supply, temperature and loading.
- **RF summation / leakage** — Budget levels include the combined signal; detection SNR tracks the wanted rf_in input. Waveforms add coherently and the ADC clips. Analytical levels use phase-averaged powers and independent noise, without predicting leakage sidelobes, coherent cancellation, or analog compression distortion.
- **ADC model** — Ideal quantization; engineering RMS signal threshold. Leakage, DC offset, jitter and measured ENOB are not modeled.
- **FFT model** — White uncorrelated noise and one-ramp acquisition; detection uses the selected FFT block threshold.
- **Analog model** — Linear signal propagation; compression limits flag violations without modeling distortion. LO drive checks are static; phase noise and settling are not propagated into detection.

## Link budget — Close target, 0 dBsm

| Stage | Part | Domain | Target signal | Target + leakage | Noise | Target SNR (dB) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| PLL/VCO | LMX2491 + HMC431 | RF | 2.00 dBm |  | -92.214 dBm | 94.214 |
| PLL Split | Planar Wilkinson | RF | -1.30 dBm |  | -92.214 dBm | 90.914 |
| TX/LO Split | Planar Wilkinson | RF | -4.60 dBm |  | -92.214 dBm | 87.614 |
| TX Atten. | PE43711B-Z | RF | -31.60 dBm |  | -92.214 dBm | 60.614 |
| LO Input Atten. | 22 / 300 / 300 ohm, 0402 | RF | -7.90 dBm |  | -92.214 dBm | 84.314 |
| TX PA | QPA9127 | RF | -12.60 dBm |  | -71.814 dBm | 59.214 |
| LO Amplifier | QPA9127 | RF | 11.10 dBm |  | -71.814 dBm | 82.914 |
| TX Output Atten. | 22 / 300 / 300 ohm, 0402 | RF | -15.90 dBm |  | -75.069 dBm | 59.169 |
| LO Output Atten. | 22 / 300 / 300 ohm, 0402 | RF | 7.80 dBm |  | -75.069 dBm | 82.869 |
| TX Coupler |  | RF | -16.40 dBm |  | -75.559 dBm | 59.159 |
| LO split 1:2 | Planar Wilkinson | RF | 4.50 dBm |  | -78.275 dBm | 82.775 |
| TX Ant. | Custom Rev.A | RF | -4.40 dBm |  | -63.559 dBm | 59.159 |
| TX-RX Isolation |  | RF | -51.40 dBm |  | -110.559 dBm | 59.159 |
| LO outputs 1/2 | Planar Wilkinson | RF | 1.20 dBm |  | -81.38 dBm | 82.58 |
| LO outputs 3/4 | Planar Wilkinson | RF | 1.20 dBm |  | -81.38 dBm | 82.58 |
| Target |  | RF | -63.11 dBm |  | -122.268 dBm | 59.159 |
| RX Ant. | Custom Rev.A | RF | -51.11 dBm |  | -92.147 dBm | 41.038 |
| RX Sum |  | RF | -51.11 dBm | -48.24 dBm | -92.085 dBm | 40.976 |
| RX LNA | QPL9504 | RF | -33.21 dBm | -30.34 dBm | -73.543 dBm | 40.334 |
| I/Q Demod. | ADL5380 | IF | -40.42 dBV | -37.55 dBV | -79.085 dBV | 38.666 |
| IF Filter | TBD | IF | -41.42 dBV | -38.55 dBV | -101.846 dBV | 60.427 |
| IF FDA | THS4551 | IF | -21.42 dBV | -18.55 dBV | -80.851 dBV | 59.433 |
| AA Filter | TBD | IF | -22.42 dBV | -19.55 dBV | -81.851 dBV | 59.433 |
| ADC | TBD | IF | -22.42 dBV | -19.55 dBV | -75.628 dBV | 53.21 |
| Range FFT |  | IF | -19.41 dBV | -16.54 dBV | -100.956 dBV | 81.548 |

## Link budget — Far target, +10 dBsm

| Stage | Part | Domain | Target signal | Target + leakage | Noise | Target SNR (dB) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| PLL/VCO | LMX2491 + HMC431 | RF | 2.00 dBm |  | -92.214 dBm | 94.214 |
| PLL Split | Planar Wilkinson | RF | -1.30 dBm |  | -92.214 dBm | 90.914 |
| TX/LO Split | Planar Wilkinson | RF | -4.60 dBm |  | -92.214 dBm | 87.614 |
| TX Atten. | PE43711B-Z | RF | -14.60 dBm |  | -92.214 dBm | 77.614 |
| LO Input Atten. | 22 / 300 / 300 ohm, 0402 | RF | -7.90 dBm |  | -92.214 dBm | 84.314 |
| TX PA | QPA9127 | RF | 4.40 dBm |  | -71.814 dBm | 76.214 |
| LO Amplifier | QPA9127 | RF | 11.10 dBm |  | -71.814 dBm | 82.914 |
| TX Output Atten. | 22 / 300 / 300 ohm, 0402 | RF | 1.10 dBm |  | -75.069 dBm | 76.169 |
| LO Output Atten. | 22 / 300 / 300 ohm, 0402 | RF | 7.80 dBm |  | -75.069 dBm | 82.869 |
| TX Coupler |  | RF | 0.60 dBm |  | -75.559 dBm | 76.159 |
| LO split 1:2 | Planar Wilkinson | RF | 4.50 dBm |  | -78.275 dBm | 82.775 |
| TX Ant. | Custom Rev.A | RF | 12.60 dBm |  | -63.559 dBm | 76.159 |
| TX-RX Isolation |  | RF | -34.40 dBm |  | -110.559 dBm | 76.159 |
| LO outputs 1/2 | Planar Wilkinson | RF | 1.20 dBm |  | -81.38 dBm | 82.58 |
| LO outputs 3/4 | Planar Wilkinson | RF | 1.20 dBm |  | -81.38 dBm | 82.58 |
| Target |  | RF | -111.11 dBm |  | -187.27 dBm | 76.159 |
| RX Ant. | Custom Rev.A | RF | -99.11 dBm |  | -92.214 dBm | -6.897 |
| RX Sum |  | RF | -99.11 dBm | -34.40 dBm | -92.151 dBm | -6.96 |
| RX LNA | QPL9504 | RF | -81.21 dBm | -16.50 dBm | -73.6 dBm | -7.611 |
| I/Q Demod. | ADL5380 | IF | -88.42 dBV | -23.71 dBV | -79.124 dBV | -9.297 |
| IF Filter | TBD | IF | -89.42 dBV | -24.71 dBV | -101.885 dBV | 12.464 |
| IF FDA | THS4551 | IF | -69.42 dBV | -4.71 dBV | -80.882 dBV | 11.461 |
| AA Filter | TBD | IF | -70.42 dBV | -5.71 dBV | -81.882 dBV | 11.461 |
| ADC | TBD | IF | -70.42 dBV | -5.71 dBV | -75.636 dBV | 5.215 |
| Range FFT |  | IF | -67.41 dBV | -2.70 dBV | -100.963 dBV | 33.552 |

## Tolerance corridors

Model endpoint envelopes, not statistical confidence intervals. Provisional inputs do not qualify hardware.

| Scenario | Nominal SNR (dB) | Minimum (dB) | Maximum (dB) | Corners |
| --- | ---: | ---: | ---: | ---: |
| Close target, 0 dBsm | 81.548 | 75.468 | 87.474 | 8192 |
| Far target, +10 dBsm | 33.552 | 27.467 | 39.496 | 8192 |

## Detection and operating limits

ADC threshold is in per-channel RMS LSBs (0 disables). SNR remains analytical even below the threshold. Range is bounded by ADC and SNR, conditional on stage validity; configured stage limits are checked at each scenario, not extrapolated to range.

| Scenario | Nominal detectable | Passing corners | ADC/SNR range corridor (m) |
| --- | --- | ---: | --- |
| Close target, 0 dBsm | True | 8192/8192 | 12.04 – 25.15 |
| Far target, +10 dBsm | True | 6359/8192 | 56.96 – 119.00 |

### Stage limits — Close target, 0 dBsm

- PLL Split / out2: -1.30 dBm; min=-5.0, max=5.0; pass; passing corners 8192/8192.
- TX Atten. / rf_in: -4.60 dBm; min=None, max=23.0; pass; passing corners 8192/8192.
- TX PA / rf_out: -12.60 dBm; min=None, max=17.0; pass; passing corners 8192/8192.
- LO Amplifier / rf_out: 11.10 dBm; min=None, max=17.0; pass; passing corners 8192/8192.
- RX LNA / rf_out: -30.34 dBm; min=None, max=17.5; pass; passing corners 8192/8192.
- I/Q Demod. / lo_in: 1.20 dBm; min=-6.0, max=6.0; pass; passing corners 8192/8192.
- I/Q Demod. / rf_in: -30.34 dBm; min=None, max=8.2; pass; passing corners 8192/8192.
- I/Q Demod. / I_out: 0.02 V_peak; min=None, max=1.0; pass; passing corners 8192/8192.
- I/Q Demod. / Q_out: 0.02 V_peak; min=None, max=1.0; pass; passing corners 8192/8192.
- IF FDA / I_out: 0.17 V_peak; min=None, max=4.54; pass; passing corners 8192/8192.
- IF FDA / Q_out: 0.17 V_peak; min=None, max=4.54; pass; passing corners 8192/8192.
- ADC / I_in: 0.11 V_rms; min=0.00025, max=None; pass; passing corners 8192/8192.
- ADC / I_in: 0.15 V_peak; min=None, max=4.096; pass; passing corners 8192/8192.
- ADC / Q_in: 0.11 V_rms; min=0.00025, max=None; pass; passing corners 8192/8192.
- ADC / Q_in: 0.15 V_peak; min=None, max=4.096; pass; passing corners 8192/8192.
- LO outputs 1/2 / out1: 1.20 dBm; min=-6.0, max=6.0; pass; passing corners 8192/8192.
- LO outputs 1/2 / out2: 1.20 dBm; min=-6.0, max=6.0; pass; passing corners 8192/8192.
- LO outputs 3/4 / out1: 1.20 dBm; min=-6.0, max=6.0; pass; passing corners 8192/8192.
- LO outputs 3/4 / out2: 1.20 dBm; min=-6.0, max=6.0; pass; passing corners 8192/8192.

### Stage limits — Far target, +10 dBsm

- PLL Split / out2: -1.30 dBm; min=-5.0, max=5.0; pass; passing corners 8192/8192.
- TX Atten. / rf_in: -4.60 dBm; min=None, max=23.0; pass; passing corners 8192/8192.
- TX PA / rf_out: 4.40 dBm; min=None, max=17.0; pass; passing corners 8192/8192.
- LO Amplifier / rf_out: 11.10 dBm; min=None, max=17.0; pass; passing corners 8192/8192.
- RX LNA / rf_out: -16.50 dBm; min=None, max=17.5; pass; passing corners 8192/8192.
- I/Q Demod. / lo_in: 1.20 dBm; min=-6.0, max=6.0; pass; passing corners 8192/8192.
- I/Q Demod. / rf_in: -16.50 dBm; min=None, max=8.2; pass; passing corners 8192/8192.
- I/Q Demod. / I_out: 0.09 V_peak; min=None, max=1.0; pass; passing corners 8192/8192.
- I/Q Demod. / Q_out: 0.09 V_peak; min=None, max=1.0; pass; passing corners 8192/8192.
- IF FDA / I_out: 0.82 V_peak; min=None, max=4.54; pass; passing corners 8192/8192.
- IF FDA / Q_out: 0.82 V_peak; min=None, max=4.54; pass; passing corners 8192/8192.
- ADC / I_in: 0.52 V_rms; min=0.00025, max=None; pass; passing corners 8192/8192.
- ADC / I_in: 0.73 V_peak; min=None, max=4.096; pass; passing corners 8192/8192.
- ADC / Q_in: 0.52 V_rms; min=0.00025, max=None; pass; passing corners 8192/8192.
- ADC / Q_in: 0.73 V_peak; min=None, max=4.096; pass; passing corners 8192/8192.
- LO outputs 1/2 / out1: 1.20 dBm; min=-6.0, max=6.0; pass; passing corners 8192/8192.
- LO outputs 1/2 / out2: 1.20 dBm; min=-6.0, max=6.0; pass; passing corners 8192/8192.
- LO outputs 3/4 / out1: 1.20 dBm; min=-6.0, max=6.0; pass; passing corners 8192/8192.
- LO outputs 3/4 / out2: 1.20 dBm; min=-6.0, max=6.0; pass; passing corners 8192/8192.
