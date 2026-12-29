# FunRad Rev.A — Generated Results

> [!warning] Generated file
> Do not edit this page manually. Regenerate it from the executable `.toyradar` configuration.

- Engine version: `1.4`
- Configuration SHA-256: `533ab9f71387ec1c16c332af5183bcc6a2c328a8ea738968fd02339e8ba52af1`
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
| TX Atten. | PE43711B-Z | Attenuation (dB) | 13 dB |
| TX PA | QPA9127 | Gain (dB) | 19 dB |
|  |  | Noise Figure (dB) | 1.4 dB |
| TX Coupler |  | Coupling (dB) | 20 dB |
|  |  | Through Loss (dB) | 0.5 dB |
| TX Ant. | Custom Rev.A | Gain (dBi) | 12 dBi |
|  |  | Direction | TX |
| Target |  | Distance (m) | 45 m |
|  |  | RCS (dBsm) | 0 dBsm |
| LO Amplifier | GALI-84+ | Gain (dB) | 12 dB |
|  |  | Noise Figure (dB) | 3 dB |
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
| TX-RX Leakage |  | Attenuation (dB) | 25 dB |
| RX Sum |  | Include added signal | True |

## Scenario summary

| Scenario | Range (m) | RCS (dBsm) | TX attenuation (dB) | SNR (dB) | Maximum range (m) | Range resolution (m) | Beat frequency (kHz) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Close target, 0 dBsm | 1 | 0 | 30 | 71.387 | 17.704 | 3.416 | 1.001 |
| Far target, +10 dBsm | 75 | 10 | 13 | 23.386 | 83.765 | 3.416 | 75.052 |

### Scenario warnings

- **Close target, 0 dBsm:** IF FDA I_out: above maximum (configured).
- **Close target, 0 dBsm:** IF FDA Q_out: above maximum (configured).
- **Close target, 0 dBsm:** ADC I_in: above maximum (ADC full scale).
- **Close target, 0 dBsm:** ADC Q_in: above maximum (ADC full scale).
- **Close target, 0 dBsm:** ADC: target-only ADC overload at a tolerance corner (-8.45 dB headroom); linear results are invalid there.
- **Far target, +10 dBsm:** RX LNA rf_out: above maximum (configured).
- **Far target, +10 dBsm:** I/Q Demod. rf_in: above maximum (configured).
- **Far target, +10 dBsm:** I/Q Demod. I_out: above maximum (configured).
- **Far target, +10 dBsm:** I/Q Demod. Q_out: above maximum (configured).
- **Far target, +10 dBsm:** IF FDA I_out: above maximum (configured).
- **Far target, +10 dBsm:** IF FDA Q_out: above maximum (configured).
- **Far target, +10 dBsm:** ADC I_in: above maximum (ADC full scale).
- **Far target, +10 dBsm:** ADC Q_in: above maximum (ADC full scale).
- **Far target, +10 dBsm:** ADC: target-only ADC overload at a tolerance corner (-25.45 dB headroom); linear results are invalid there.

## Open definitions

- **Hardware qualification** — Gain/loss tolerances and typical operating screens require validation at actual supply, temperature and loading.
- **RF summation / leakage** — Budget levels include the combined signal; detection SNR tracks the wanted rf_in input. Waveforms add coherently and the ADC clips. Analytical levels use phase-averaged powers and independent noise, without predicting leakage sidelobes, coherent cancellation, or analog compression distortion.
- **ADC model** — Ideal quantization; engineering RMS signal threshold. Leakage, DC offset, jitter and measured ENOB are not modeled.
- **FFT model** — White uncorrelated noise and one-ramp acquisition; detection uses the selected FFT block threshold.
- **Analog model** — Linear signal propagation; compression limits flag violations without modeling distortion. LO drive checks are static; phase noise and settling are not propagated into detection.

## Link budget — Close target, 0 dBsm

| Stage | Part | Domain | Signal | Noise | SNR (dB) |
| --- | --- | --- | ---: | ---: | ---: |
| PLL/VCO | LMX2491 + HMC431 | RF | 2.00 dBm | -92.214 dBm | 94.214 |
| PLL Split | Planar Wilkinson | RF | -1.30 dBm | -92.214 dBm | 90.914 |
| TX/LO Split | Planar Wilkinson | RF | -4.60 dBm | -92.214 dBm | 87.614 |
| TX Atten. | PE43711B-Z | RF | -34.60 dBm | -92.214 dBm | 57.614 |
| LO Amplifier | GALI-84+ | RF | 7.40 dBm | -77.214 dBm | 84.614 |
| TX PA | QPA9127 | RF | -15.60 dBm | -71.814 dBm | 56.214 |
| LO split 1:2 | Planar Wilkinson | RF | 4.10 dBm | -80.361 dBm | 84.461 |
| TX Coupler |  | RF | -16.10 dBm | -72.309 dBm | 56.209 |
| LO outputs 1/2 | Planar Wilkinson | RF | 0.80 dBm | -83.35 dBm | 84.15 |
| LO outputs 3/4 | Planar Wilkinson | RF | 0.80 dBm | -83.35 dBm | 84.15 |
| TX Ant. | Custom Rev.A | RF | -4.10 dBm | -60.309 dBm | 56.209 |
| Target |  | RF | -62.81 dBm | -119.018 dBm | 56.209 |
| TX-RX Leakage |  | RF | -29.10 dBm | -84.506 dBm | 55.406 |
| RX Sum |  | RF | -29.10 dBm | -84.504 dBm | 55.406 |
| RX Ant. | Custom Rev.A | RF | -17.10 dBm | -72.458 dBm | 55.36 |
| RX LNA | QPL9504 | RF | 0.80 dBm | -54.55 dBm | 55.352 |
| I/Q Demod. | ADL5380 | IF | -6.41 dBV | -61.735 dBV | 55.327 |
| IF Filter | TBD | IF | -7.41 dBV | -84.496 dBV | 77.088 |
| IF FDA | THS4551 | IF | 12.59 dBV | -64.476 dBV | 77.067 |
| AA Filter | TBD | IF | 11.59 dBV | -65.476 dBV | 77.067 |
| ADC | TBD | IF | 11.59 dBV | -65.168 dBV | 76.759 |
| Range FFT |  | IF | 14.60 dBV | -90.495 dBV | 105.097 |

## Link budget — Far target, +10 dBsm

| Stage | Part | Domain | Signal | Noise | SNR (dB) |
| --- | --- | --- | ---: | ---: | ---: |
| PLL/VCO | LMX2491 + HMC431 | RF | 2.00 dBm | -92.214 dBm | 94.214 |
| PLL Split | Planar Wilkinson | RF | -1.30 dBm | -92.214 dBm | 90.914 |
| TX/LO Split | Planar Wilkinson | RF | -4.60 dBm | -92.214 dBm | 87.614 |
| TX Atten. | PE43711B-Z | RF | -17.60 dBm | -92.214 dBm | 74.614 |
| LO Amplifier | GALI-84+ | RF | 7.40 dBm | -77.214 dBm | 84.614 |
| TX PA | QPA9127 | RF | 1.40 dBm | -71.814 dBm | 73.214 |
| LO split 1:2 | Planar Wilkinson | RF | 4.10 dBm | -80.361 dBm | 84.461 |
| TX Coupler |  | RF | 0.90 dBm | -72.309 dBm | 73.209 |
| LO outputs 1/2 | Planar Wilkinson | RF | 0.80 dBm | -83.35 dBm | 84.15 |
| LO outputs 3/4 | Planar Wilkinson | RF | 0.80 dBm | -83.35 dBm | 84.15 |
| TX Ant. | Custom Rev.A | RF | 12.90 dBm | -60.309 dBm | 73.209 |
| Target |  | RF | -110.81 dBm | -184.02 dBm | 73.209 |
| TX-RX Leakage |  | RF | -12.10 dBm | -84.506 dBm | 72.406 |
| RX Sum |  | RF | -12.10 dBm | -84.506 dBm | 72.406 |
| RX Ant. | Custom Rev.A | RF | -0.10 dBm | -72.46 dBm | 72.36 |
| RX LNA | QPL9504 | RF | 17.80 dBm | -54.552 dBm | 72.352 |
| I/Q Demod. | ADL5380 | IF | 10.59 dBV | -61.737 dBV | 72.326 |
| IF Filter | TBD | IF | 9.59 dBV | -84.498 dBV | 94.087 |
| IF FDA | THS4551 | IF | 29.59 dBV | -64.477 dBV | 94.067 |
| AA Filter | TBD | IF | 28.59 dBV | -65.477 dBV | 94.067 |
| ADC | TBD | IF | 28.59 dBV | -65.169 dBV | 93.759 |
| Range FFT |  | IF | 31.60 dBV | -90.496 dBV | 122.096 |

## Tolerance corridors

Model endpoint envelopes, not statistical confidence intervals. Provisional inputs do not qualify hardware.

| Scenario | Nominal SNR (dB) | Minimum (dB) | Maximum (dB) | Corners |
| --- | ---: | ---: | ---: | ---: |
| Close target, 0 dBsm | 71.387 | 69.541 | 72.654 | 4096 |
| Far target, +10 dBsm | 23.386 | 21.540 | 24.653 | 4096 |

## Detection and operating limits

ADC threshold is in per-channel RMS LSBs (0 disables). SNR remains analytical even below the threshold. Range is bounded by ADC and SNR, conditional on stage validity; configured stage limits are checked at each scenario, not extrapolated to range.

| Scenario | Nominal detectable | Passing corners | ADC/SNR range corridor (m) |
| --- | --- | ---: | --- |
| Close target, 0 dBsm | False | 511/4096 | 12.46 – 25.15 |
| Far target, +10 dBsm | False | 0/4096 | 58.96 – 119.00 |

### Stage limits — Close target, 0 dBsm

- PLL Split / out2: -1.30 dBm; min=-5.0, max=5.0; pass; passing corners 4096/4096.
- TX Atten. / rf_in: -4.60 dBm; min=None, max=23.0; pass; passing corners 4096/4096.
- TX PA / rf_out: -15.60 dBm; min=None, max=17.0; pass; passing corners 4096/4096.
- LO Amplifier / rf_out: 7.40 dBm; min=None, max=15.5; pass; passing corners 4096/4096.
- RX LNA / rf_out: 0.80 dBm; min=None, max=17.5; pass; passing corners 4096/4096.
- I/Q Demod. / lo_in: 0.80 dBm; min=-6.0, max=6.0; pass; passing corners 4096/4096.
- I/Q Demod. / rf_in: 0.80 dBm; min=None, max=8.2; pass; passing corners 4096/4096.
- I/Q Demod. / I_out: 0.68 V_peak; min=None, max=1.0; pass; passing corners 3880/4096.
- I/Q Demod. / Q_out: 0.68 V_peak; min=None, max=1.0; pass; passing corners 3880/4096.
- IF FDA / I_out: 6.03 V_peak; min=None, max=4.54; above maximum; passing corners 550/4096.
- IF FDA / Q_out: 6.03 V_peak; min=None, max=4.54; above maximum; passing corners 550/4096.
- ADC / I_in: 3.80 V_rms; min=0.00025, max=None; pass; passing corners 4096/4096.
- ADC / I_in: 5.37 V_peak; min=None, max=4.096; above maximum; passing corners 563/4096.
- ADC / Q_in: 3.80 V_rms; min=0.00025, max=None; pass; passing corners 4096/4096.
- ADC / Q_in: 5.37 V_peak; min=None, max=4.096; above maximum; passing corners 563/4096.
- LO outputs 1/2 / out1: 0.80 dBm; min=-6.0, max=6.0; pass; passing corners 4096/4096.
- LO outputs 1/2 / out2: 0.80 dBm; min=-6.0, max=6.0; pass; passing corners 4096/4096.
- LO outputs 3/4 / out1: 0.80 dBm; min=-6.0, max=6.0; pass; passing corners 4096/4096.
- LO outputs 3/4 / out2: 0.80 dBm; min=-6.0, max=6.0; pass; passing corners 4096/4096.

### Stage limits — Far target, +10 dBsm

- PLL Split / out2: -1.30 dBm; min=-5.0, max=5.0; pass; passing corners 4096/4096.
- TX Atten. / rf_in: -4.60 dBm; min=None, max=23.0; pass; passing corners 4096/4096.
- TX PA / rf_out: 1.40 dBm; min=None, max=17.0; pass; passing corners 4096/4096.
- LO Amplifier / rf_out: 7.40 dBm; min=None, max=15.5; pass; passing corners 4096/4096.
- RX LNA / rf_out: 17.80 dBm; min=None, max=17.5; above maximum; passing corners 1760/4096.
- I/Q Demod. / lo_in: 0.80 dBm; min=-6.0, max=6.0; pass; passing corners 4096/4096.
- I/Q Demod. / rf_in: 17.80 dBm; min=None, max=8.2; above maximum; passing corners 0/4096.
- I/Q Demod. / I_out: 4.79 V_peak; min=None, max=1.0; above maximum; passing corners 0/4096.
- I/Q Demod. / Q_out: 4.79 V_peak; min=None, max=1.0; above maximum; passing corners 0/4096.
- IF FDA / I_out: 42.66 V_peak; min=None, max=4.54; above maximum; passing corners 0/4096.
- IF FDA / Q_out: 42.66 V_peak; min=None, max=4.54; above maximum; passing corners 0/4096.
- ADC / I_in: 26.88 V_rms; min=0.00025, max=None; pass; passing corners 4096/4096.
- ADC / I_in: 38.02 V_peak; min=None, max=4.096; above maximum; passing corners 0/4096.
- ADC / Q_in: 26.88 V_rms; min=0.00025, max=None; pass; passing corners 4096/4096.
- ADC / Q_in: 38.02 V_peak; min=None, max=4.096; above maximum; passing corners 0/4096.
- LO outputs 1/2 / out1: 0.80 dBm; min=-6.0, max=6.0; pass; passing corners 4096/4096.
- LO outputs 1/2 / out2: 0.80 dBm; min=-6.0, max=6.0; pass; passing corners 4096/4096.
- LO outputs 3/4 / out1: 0.80 dBm; min=-6.0, max=6.0; pass; passing corners 4096/4096.
- LO outputs 3/4 / out2: 0.80 dBm; min=-6.0, max=6.0; pass; passing corners 4096/4096.
