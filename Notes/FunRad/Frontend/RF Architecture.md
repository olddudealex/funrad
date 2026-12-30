---
permalink: RF-Architecture
---

# RF Architecture

FunRad is a small 5.8 GHz FMCW radar. This page describes the signal path and the decisions behind it. It deliberately does not duplicate the full mathematics or every workbook result.

- Current agreed and provisional values: [[FunRad Rev.A Specification]]
- Full link-budget and noise derivations: [[RF Calculations]]
- Numerical workbook: [[FunRad Stages Calculations.ods]]
- Generated simulator configuration and results: [[Generated/FunRad Rev.A Results]]
- TX coupler 3-D EM design and tuning: [[TX Coupler EM Method]]
- Work to close before implementation: [[Simulation Closure Checklist]]

![[FunRadBlockDiagram.excalidraw.svg|697]]

The VCO output is split twice. The first Wilkinson divider sits right after the VCO: one output goes back to the PLL, the other goes on to the second divider, which feeds the TX and LO paths. The TX attenuator sets the transmitted level without changing the PA operating point definition. The LO branch is amplified and divided for the receive channels. Each receiver converts the 5.8 GHz echo directly to differential baseband, limits the noise bandwidth to 1 MHz, drives the ADC with a fully differential amplifier, and then forms a range spectrum digitally.

## VCO and PLL feedback

| Stage | Part | Nominal gain/loss (dB) | Nominal output (dBm) | Comment |
| --- | --- | ---: | ---: | --- |
| VCO | HMC431 | — | 2 | Datasheet minimum is -1 dBm |
| First 1:2 divider | Planar Wilkinson | -3 | -1 | One output to the PLL, the other to the TX/LO divider |
| PLL input Fin | LMX2491 | — | -1 | Allowed: -5 to +5 dBm |

With the weakest VCO, Fin gets -4 dBm, minus the extra loss of the divider and the track. That leaves less than 1 dB of margin, so keep the track to Fin short. In simulation the [[Wilkinson Divider Options|divider]] itself loses about 0.4 dB more than the ideal 3 dB.

**Why a Wilkinson and not a resistive divider?** A resistive divider that takes only a little power from the VCO is too weak for Fin here. The Wilkinson also isolates its outputs, so reflections from the PLL input disturb the TX and LO paths less. The price is 3 dB less power for TX and LO.

## TX path

| Stage | Part | Nominal gain/loss (dB) | Nominal output (dBm) | Comment |
| --- | --- | ---: | ---: | --- |
| First 1:2 divider | Planar Wilkinson | -3 | -1 | From the VCO, see above |
| Second 1:2 divider | Planar Wilkinson | -3 | -4 | Ideal division shown; layout loss must be added later |
| Step attenuator | PE43711B-Z | -10 | -14 | One operating example, not the only setting. Includes its own insertion loss, 2.4 dB |
| PA | QPA9127 | +19 | 5 | Nominal output for the example setting |
| Fixed attenuator | 22 Ω in series, 300 Ω to ground on both sides | -3.3 | 1.7 | Improves the PA output match, see below |

**Why a fixed attenuator after the PA?** At 5.8 GHz the output return loss of the QPA9127 is only about 3 dB: it reflects about half of the power that comes back from the coupler or the antenna. The TX power would then change with the antenna match across the chirp. The attenuator improves the return loss to more than 9 dB. The price is 3.3 dB of maximum output power, now about +8.7 dBm at the attenuator output. The step attenuator is set 3 dB lower to keep almost the same TX power. To bypass the fixed attenuator, fit 0 Ω in series and leave out the two resistors to ground.

The directional coupler after the fixed attenuator provides a measurement or monitoring path. It is the [[Half-wave Coupler Design|half-wave coupler]] with two AD8318 detectors, for forward and reflected power (see [[Power Detector Matching]]). The calibration method is still open.

## LO distribution

| Stage | Part | Nominal gain/loss (dB) | Nominal output (dBm) | Comment |
| --- | --- | ---: | ---: | --- |
| Second 1:2 divider | Planar Wilkinson | -3 | -4 | LO branch input, shared with the TX path |
| Fixed attenuator | 22 Ω in series, 300 Ω to ground on both sides | -3.3 | -7.3 | Sets the drive and improves the match for the divider before it |
| LO amplifier | QPA9127 | +19 | 11.7 | Same part and circuit as the TX PA, always on |
| Fixed attenuator | 22 Ω in series, 300 Ω to ground on both sides | -3.3 | 8.4 | Improves the output match of the amplifier |
| 1:4 divider | Three 1:2 planar Wilkinsons | -6 | 2.4 per output | One output for each receive channel |

These are ideal values. With the real divider losses each mixer gets **about +1 dBm**, and about -2 dBm with the weakest VCO. Track loss is not included. The ADL5380 allows -6 to +6 dBm; at 5.8 GHz its noise figure rises from 15.5 dB at 0 dBm to about 19 dB at -6 dBm.

**Why the same amplifier as in the TX path?** The first choice was the GALI-84+ with 12 dB gain. After the PLL divider was added, it could give only about -1.6 dBm per mixer. It also needs about 5.8 V at 100 mA and a bias resistor, so at least an 8 V supply. The QPA9127 runs from 5 V at 70 mA, has enough gain for both attenuators, and is already on the board. Its datasheet gives no phase noise, so this is still to be measured.

**Why an attenuator after it?** The dividers isolate their outputs only if their input sees about 50 Ω. The QPA9127 alone reflects about half of the power there (3 dB return loss), with the attenuator only about a tenth (9.6 dB). See [[Wilkinson Divider Options#1:4 divider for the LO|the 1:4 divider]].

<span style="color:red">Gain tolerance, temperature and PCB loss of the LO path must still be checked together.</span>

## RX and IF path

| Stage | Part / setting | Value used now | Status |
| --- | --- | ---: | --- |
| LNA | QPL9504 | 17.9 dB gain, 0.66 dB NF | Working value at 5.8 GHz, unmatched. With the [[LNA Matching\|line match]]: 21.4 dB and 0.83 dB, not yet in the calculations |
| I/Q demodulator | ADL5380 | 5.8 dB voltage gain, 15.5 dB NF | Working value. One TDK HHM1907B1 balun at the RF input and one at the LO input |
| First IF filter | To be designed | 1 MHz noise bandwidth, 1 dB insertion loss | <span style="color:red">Transfer function not defined</span> |
| Differential driver | THS4551 | 20 dB differential gain | Working circuit assumption |
| Anti-alias filter | To be designed | 1 MHz noise bandwidth, 1 dB insertion loss | <span style="color:red">Transfer function not defined</span> |
| ADC | Current model | 14 bit, 3.5 MS/s, 8.192 Vpp differential span | Provisional |

The RF chain is calculated in dBm. Cells I9 and J9 in the RX worksheets mark the explicit change from RF power to RMS voltage in a 50 Ω reference system. From that point the IF signal and noise are propagated in dBV. The complete conversion and noise equations are in [[RF Calculations]].

The THS4551 is treated as a circuit, not as a single unexplained noise-figure value. Its input-voltage noise, input-current noise, feedback resistors, gain resistors, noise gain, and equivalent noise bandwidth are combined to obtain output-referred added noise. That result is then combined with the amplified noise already present at its input.

## Reference cases

The design cases are 1 m and 150 m targets, each evaluated at 0 dBsm and -10 dBsm. They are intended to expose both ADC overload at close range and sensitivity at long range. TX attenuation is part of each case rather than a hidden global assumption.

<span style="color:red">After the antenna-gain correction in the simulator, the received-power values in the workbook, simulator, and reference specification must be compared once more before any SNR or maximum-range number is treated as a design guarantee.</span>

## What is chosen and what remains open

The 5.8 GHz carrier, 150 MHz working sweep bandwidth, 1 MHz IF bandwidth, QPL9504, ADL5380, and THS4551 are the present Rev.A direction. They are not a promise that every surrounding component value or interface is finished.

The items that need joint decisions are kept in [[Simulation Closure Checklist]]. The most important are:

- the exact ADC full-scale, LSB, quantisation-noise, SINAD/ENOB, and clipping conventions;
- the number of acquired samples per ramp, FFT length, window, FFT-bin noise bandwidth, and meaning of processing gain;
- sawtooth timing, reset/settling interval, and the resulting velocity model;
- the exact IF and anti-alias filters;
- TX-to-RX leakage, compression margins, phase noise, chirp nonlinearity, and spurs;
- final number of receive channels and the corresponding LO distribution;
- power tree, reference clock, PCB stack-up, shielding, and mechanical partitioning.

These are intentionally marked as open instead of being filled with convenient assumptions.

## Document rule

[[FunRad Rev.A Specification]] is the short source of truth for configuration. [[FunRad Stages Calculations.ods]] is the numerical model, [[RF Calculations]] explains the equations, and this page explains the architecture. When an agreed parameter changes, all affected sources should be updated in the same pass.
