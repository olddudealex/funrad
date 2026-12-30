# Simulation Closure Checklist

This page preserves the work to do before the simulator becomes the verified reference model. We will take it step by step later; no unresolved item here is assumed to be accepted.

The versioned executable configuration and current machine-generated output are available in `Simulation/configs/FunRad.RevA.toyradar` and [[Generated/FunRad Rev.A Results]]. Their presence does not close the unresolved ADC, FFT, waveform, or hardware-validity decisions below.

## Software closure pass — 2026-10-10

See [[Simulation Tolerances and Reporting]] for the implemented conventions, provisional tolerance table, report generation, validation evidence, and remaining hardware inputs. The software pass is not hardware sign-off. Existing workbook comparisons predate the ADC/FFT corrections and must be repeated.

The reference cases now follow the saved configuration: 1 m / 0 dBsm, 1 m / −10 dBsm, 45 m / 0 dBsm and 85 m / +10 dBsm.

## Already corrected

- [x] Count TX and RX antenna gain once in the radar equation.
- [x] Introduce the receiver $kT_0B$ noise floor at the RX input.
- [x] Use $kT_0B(F-1)$ for device-added LNA noise when source noise is propagated separately.
- [x] Make passive loss add thermal noise and therefore degrade SNR.
- [x] Align the QPL9504 working NF with the 0.66 dB value at 5.8 GHz.

These corrections now have automated regression coverage. Provisional tolerance bounds and software golden cases do not replace independent hardware/workbook qualification.

## Step 1 — Golden reference cases

- [x] Recalculate the current four saved cases after the model fixes (old 150 m cases superseded).
- [x] Choose the TX attenuator setting for each case.
- [ ] Repeat the independent workbook comparison at RX antenna, LNA, mixer, FDA, ADC and FFT-bin checkpoints after the engine 1.1 ADC/FFT corrections. Earlier nominal comparisons are not sign-off for the new conventions.
- [x] Store tolerances, not only nominal values.

Automated software baselines are stored for the four current cases. Done when independent workbook checkpoint values and component tolerance evidence are also agreed.

## Step 2 — ADC meaning

This step needs a deliberate decision rather than an automatic edit.

- [ ] Confirm whether 8.192 V means differential peak-to-peak span and define the allowed common-mode range.
- [x] Define one LSB from the selected span and code convention.
- [x] Choose whether analytical quantisation noise uses $\Delta/\sqrt{12}$, ideal full-scale-sine SQNR, datasheet SINAD/ENOB, or more than one clearly labelled result.
- [ ] Set overload margin for target, leakage, DC offset, noise, and tolerances.
- [ ] Check THS4551 linear output swing and ADC input-network settling.

Done when voltage, code, clipping, and noise plots all use the same stated conventions.

## Step 3 — Sampling and FFT meaning

- [ ] Choose the usable acquisition interval inside one ramp.
- [ ] Derive samples per ramp from $f_s$ and that interval.
- [x] Choose FFT length separately from the number of real samples; label zero padding correctly.
- [x] Choose the window and calculate its coherent gain and equivalent noise bandwidth.
- [x] Keep total analog noise, noise per FFT bin, and displayed spectrum scaling as separate quantities.
- [x] Derive range-bin spacing and physical range resolution from the actual observed sweep bandwidth.

Synthetic coherent-tone, zero-padding and white-noise tests pass for the discrete white-noise convention. Hardware acquisition timing and colored IF-noise integration remain open.

## Step 4 — Waveform timing and velocity

- [ ] Freeze sawtooth or triangular operation for Rev.A.
- [ ] Define ramp, reset, settling, idle, and repetition timing.
- [x] Make maximum unambiguous velocity depend on the selected waveform and repetition interval.
- [ ] Exclude invalid reset/settling samples from processing.

Done when the UI, simulator equations, and specification use the same timing diagram.

## Step 5 — Large-signal validity

- [ ] Add or verify compression checks for the PA, LNA, demodulator, THS4551, and ADC.
- [x] Include gain, attenuator, splitter, and filter tolerances in close-target limits.
- [ ] Validate ADL5380 operation against LO drive across all four LO outputs.
- [ ] Show minimum usable range as well as maximum range.

Done when every stage reports headroom and invalid operating points are visibly rejected or flagged.

## Step 6 — Effects outside the thermal-noise budget

- [ ] Add a TX-to-RX leakage scenario including antenna coupling and PCB/enclosure coupling.
- [ ] Define whether PLL phase noise, chirp nonlinearity, spurs, DC offset, I/Q imbalance, and image rejection affect detection or are illustration-only.
- [ ] Add clock jitter using the selected ADC input-frequency assumptions.
- [ ] Add amplitude flatness and group-delay variation after the IF filters are designed.

Done when each plot is labelled either performance-affecting or illustrative, with no ambiguous middle state.

## Step 7 — Configuration and regression safety

- [x] Replace or migrate the stale 77 GHz `PLL_Option.toyradar` preset and old parameter names.
- [x] Reconcile the simulator LO chain with the GALI-84+ and 1:4 hardware architecture.
- [x] Add unit tests for radar equation, $kT_0B$, cascaded noise, passive loss, ADC scaling, FFT-bin noise, and range resolution.
- [x] Add the four golden end-to-end cases.
- [x] Mark calculated estimates separately from datasheet-qualified or measured values.

Done when changes that disturb a reference value fail a test instead of silently changing a plot.

## Later implementation gate

KiCad floorplanning can start before this checklist is complete. Detailed schematic decisions need the reference waveform, channel count, ADC interface, major parts, and power/clock direction. PCB layout release should wait for the power tree, PLL/VCO, LO distribution, IF/ADC interface, compression/leakage checks, mechanical stack-up, shielding, and bring-up strategy.


## Operating-level screening update (2026-10-10)

- [x] Add editable RF/LO and differential IF signal operating bounds, with input/output markers on budget plots and corner margins.
- [x] Check ADL5380 drive on all four LO leaves; keep analytical SNR independent of the configured ADC detectability threshold.
- [x] Record datasheet sources, test conditions and provisional screens in [[Simulation Tolerances and Reporting]]. Exclude absolute maximum ratings.
- [x] Use the RF Architecture diagram's supply colors. THS4551: 5 V rail; user-approved provisional 2.5 V output common mode and 1 kohm differential load.
- [x] Resolve GALI-84+ 5 V diagram rail against its specified 100 mA device bias voltage and feed circuit. Replaced by the QPA9127, which runs from 5 V (2026-12-30).
- [x] Update the simulator LO chain and the workbook: QPA9127 with a 3.3 dB attenuator before and after it instead of the GALI-84+ (2026-12-30).
- [ ] Qualify QPA9127 compression at 5.8 GHz; 17 dBm remains the architecture's provisional screen.
- [ ] Calibrate PE43711 total loss versus command at 5.8 GHz. Saved 10/27 dB cases include insertion loss; proposed 1.25 dB differs from current datasheet high-band data.

Signal screening is implemented; hardware closure remains open where datasheet conditions, actual bias, matching, common mode or loading are not confirmed.
