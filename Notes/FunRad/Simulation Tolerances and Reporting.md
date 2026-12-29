# Simulation Tolerances and Reporting

The Obsidian specification and this note are authoritative for engineering decisions. The `.toyradar` file is their executable representation. HTML, PNG and JSON are generated evidence; never edit them to change the design. Update the notes and executable inputs together, then regenerate the report.

## Current reference cases

The current saved cases are retained: 1 m / 0 dBsm / 27 dB TX attenuation; 1 m / −10 dBsm / 27 dB; 45 m / 0 dBsm / 10 dB; 85 m / +10 dBsm / 10 dB. The attenuation is 6 dB lower than at first: 3 dB because of the divider for the PLL, and 3 dB because of the fixed 3.3 dB attenuator after the PA. They replace the old 150 m examples. These are analysis cases, not probability-of-detection guarantees.

## Provisional tolerance inputs

All deviations below are engineering assumptions authorized for analysis. None is a datasheet-qualified or measured limit.

| Block parameter | Minus | Plus | Unit |
| --- | ---: | ---: | --- |
| Source splitter insertion loss | 0.1 | 0.1 | dB |
| TX attenuation | 0.5 | 0.5 | dB |
| TX PA gain | 1.0 | 1.0 | dB |
| TX fixed attenuator after the PA | 0.3 | 0.3 | dB |
| TX coupler through loss | 0.2 | 0.2 | dB |
| TX antenna gain | 1.0 | 1.0 | dB |
| RX antenna gain | 1.0 | 1.0 | dB |
| RX LNA gain | 0.8 | 0.8 | dB |
| Demodulator voltage gain | 0.5 | 0.5 | dB |
| First IF filter insertion loss | 0.2 | 0.2 | dB |
| FDA gain | 0.5 | 0.5 | dB |
| Anti-alias filter insertion loss | 0.2 | 0.2 | dB |

The model supports asymmetric absolute deviations, evidence status and source text. Tolerances belong to the base hardware definition and apply around each scenario's effective nominal values. Shared upstream components vary once across all downstream branches. Parameters without tolerance metadata are held fixed, not assumed perfect in hardware. In particular, NF, VCO power, LO tolerances, temperature, impedance, frequency response, correlation and environmental variation are not covered by this initial budget.

The report evaluates 2,048 independent endpoint combinations plus nominal for each case. Corridors are minimum/maximum values over those evaluated model states. They are not probability intervals, production yield estimates, or a proof that nonlinear interior extrema cannot exceed the endpoint envelope. Exhaustive analysis rejects more than 14 varying parameters rather than silently switching to sampling.

## ADC convention and configurable detection threshold (engine 1.2)

The working ±4.096 V differential convention means an 8.192 V span. At 14 bits, one LSB is 0.5 mV. Ideal analytical RMS quantization noise is Δ/√12 = approximately 144.34 µV per channel. Signed ideal codes range from −8192 through +8191. Sample quantization clips to those codes.

The ADC has a configurable `minimum_signal_lsb` engineering threshold, default 0.5 LSB **RMS per channel**, matching the historical comparison convention. Zero disables this threshold. Below it, the target is marked undetectable without replacing signal or SNR by a sentinel. Ideal analytical quantization noise remains Δ/√12. This cutoff is a chosen engineering rule, not a universal physical limit for noisy/dithered ADC signals.

Estimated maximum range is the smaller of the SNR extrapolation and ADC-threshold extrapolation. The current +10 dBsm case returns 85.224 m nominal; its SNR-only extrapolation remains approximately 301.332 m and is not presented as ADC-limited detection range. At 85 m, tolerances can cross the threshold. Reports show passing/evaluated corners, not detection probability or manufacturing yield.

## Per-stage level limits

Each block has optional `level_limits` indexed by an input or output port name. RF/LO ports accept dBm. IF ports accept `V_rms` or `V_peak` magnitude limits, with peak = √2 × RMS under the sinusoidal target assumption. Limits do not represent common-mode voltages. Either minimum, maximum, or both can be enabled. Unknown hardware limits are left unset.

Select a block and expand **Stage level limits** to enter bounds, then **Apply stage limits**. Limits apply to the shared base hardware across scenarios and persist with the configuration. Nominal status appears in the properties panel; reports include each port's level, bound, margin corridor and passing corner count. The ADC also automatically checks its configured RMS threshold and full-scale peak on each connected input channel.

A scenario is marked detectable only when analytical SNR, the ADC threshold, and every configured stage limit pass. Limits flag invalid operating points; they do not simulate amplifier compression or clamp analog levels. The displayed ADC/SNR range estimate is conditional on stage validity: arbitrary stage limits are checked at the scenario range, not extrapolated to a full usable-range interval. Unconfigured hardware limits remain unqualified.

ADC sample times now use the requested sample rate instead of relabelling integer-decimated data with a different rate. Interpolation is used for the waveform display; anti-alias filtering belongs upstream. This does not qualify the real ADC input network.

The selected ADC part, differential/common-mode limits, ENOB/SINAD, settling, jitter and total overload allowance remain open. Reported ADC headroom covers only a sinusoidal target peak; leakage, DC and noise peaks must be added before hardware acceptance.

## Acquisition and FFT

Acquisition start and duration are editable on the FFT block in microseconds. Duration zero means the rest of the first ramp. Only samples inside that ramp are used. FFT length limits the number used; larger FFTs zero-pad without improving physical resolution or SNR.

The current provisional settings use start 0, duration 0 and FFT length 1024. At 3.5 MS/s these observe 292.57 µs and 43.886 MHz of the 150 MHz/ms sweep. Physical resolution and unpadded bin spacing are approximately 3.4156 m. A full 1 ms acquisition would contain 3500 samples before any settling exclusion and could recover approximately 1 m nominal sweep resolution. The hardware-valid acquisition interval is not frozen.

Hann coherent gain and equivalent noise bandwidth are calculated from the actual finite window. FFT amplitudes are divided by the sum of window weights. For N=1024 the coherent gain is 0.499512 and ENBW is 1.501466 bins. Noise per bin uses integrated sampled noise × ENBW/N. This assumes white, uncorrelated sampled noise; the colored analog-filter PSD must be integrated for hardware-qualified bin noise. The ideal bandwidth-based resolution is distinct from the window-broadened response of two targets.

Sawtooth velocity uses one ramp repetition; triangular operation uses two ramps. Optional `analyses.reset_idle_s` adds repetition overhead for the velocity estimate only. Its working value is zero. Reset/idle waveform synthesis and measured settling behavior remain open.

## LO and effects coverage

The LO chain now contains a 12 dB GALI-84+ working gain and three two-way splitters representing a 1:4 network. Each two-way splitter assumes 0.3 dB excess loss. All four leaf outputs appear in the report; only one receive channel is simulated. The LO amplifier NF placeholder is explicitly open and LO noise does not currently affect demodulator performance. Loading, compression, imbalance, and ADL5380 LO acceptance remain unverified.

Thermal noise, configured gains/losses, ideal quantization noise and analytical FFT noise gain affect the reported budget. PLL phase-noise curves are illustrative. TX/RX leakage, chirp nonlinearity, spurs, DC offset, I/Q errors, clock jitter and measured IF amplitude/group delay are not qualified performance effects in this model. Their absence is not a zero-error hardware claim.

## Reports and reproducibility

[[Generated/FunRad Rev.A Results]] contains the portable summary and a static overview. Its linked HTML report contains offline Plotly figures, tables, assumptions, LO levels and the complete input snapshot. JSON stores the same inputs and results. The engine version and configuration SHA-256 identify which inputs produced each report.

Generate the vault bundle from the repository root:

```powershell
Simulation\.venv\Scripts\python.exe Simulation\main.py calculate Simulation\configs\FunRad.RevA.toyradar --json-output "Notes\FunRad\Generated\FunRad Rev.A Results.json" --markdown-output "Notes\FunRad\Generated\FunRad Rev.A Results.md" --html-output "Notes\FunRad\Generated\FunRad Rev.A Results.html"
```

In the GUI, use **File → Export HTML + Markdown report**. That exports the current in-memory base and all scenarios to `Simulation/generated`, including unsaved edits. Use **Apply tolerances** in a selected block's properties to edit the hardware bounds; save the configuration to persist them.

## Closure status

The software now has tested tolerance propagation, ADC scaling, finite-window FFT normalization, first-ramp acquisition, waveform-dependent velocity, a current preset, explicit LO topology, and reproducible dual-format reporting. Regression fixtures freeze software outputs, not independent workbook or hardware qualification.

Remaining closure requires the ADC part and interface/common-mode data; an accepted ramp/reset/settling plan; compression limits for PA/LNA/mixer/FDA; measured or datasheet-backed tolerances; allowable LO drive at all four outputs; leakage/coupling estimates; impairment and jitter budgets; designed IF-filter amplitude/group delay; and an updated independent workbook comparison after the numerical fixes. Minimum usable range cannot be qualified until those large-signal and leakage limits exist.


### Limit overlays

Power-budget charts show limits at the output checkpoint carrying the constrained signal. A downstream input limit therefore shares the previous stage output position. Input and output limits are offset and separately labelled; HTML uses open/filled triangles and min/max uses up/down markers. Hover identifies the stage, port, original unit and bound. IF voltage limits convert to RMS dBV. Only the plotted port is overlaid (other ports remain in the constraint table); zero-voltage bounds cannot be drawn on a finite dBV axis. Limits are not added to SNR or illustrative waveform plots.


## Operating limits and power rails (2026-10-10)

[[Frontend/RF Architecture]] and the colored [[Excalidraw/FunRadBlockDiagram.excalidraw]] are the source for power rails. Pink means 5 V, green 3.3 V, yellow 3 V, purple 10 V, blue passive. PA, LNA, ADL5380, IF amplifier and GALI-84+ are pink. THS4551 uses that 5 V rail; output common mode 2.5 V and differential load 1 kohm are user-approved provisional circuit assumptions.

Only operating signal bounds are configured. Absolute maximum/damage ratings are excluded. No arbitrary minimum RF amplitude is invented for amplifiers: sensitivity follows noise and the configurable ADC threshold. The app and HTML/Markdown reports show numeric operating bounds without per-bound source, conditions or notes fields. Engineering evidence and circuit assumptions belong in this Obsidian note; legacy saved provenance remains loadable and is retained in the JSON input snapshot. HTML report RF and IF plots show input/output bounds separately. The app power-budget plots show signal and noise only, without limit markers or limit legend entries. Connected LO ports retain ordinary operating checks; there is no separate LO report plot.

| Part / port | Active bound | Evidence and conditions |
| --- | --- | --- |
| PE43711 RF input | max +23 dBm | [Recommended CW power](https://www.psemi.com/pdf/datasheets/pe43711ds.pdf), >48 MHz to 6 GHz, 50 ohm |
| QPL9504 RF output | max +17.5 dBm | [Typical EVB-01 data](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6309/QPL9504EVB-01.pdf), 5 V, 25 C; lowest tabulated typical OP1dB over 5-6 GHz, provisional screening bound |
| QPA9127 RF output | max +17 dBm | Architecture diagram provisional screening value. [Manufacturer datasheet](https://www.mouser.com/pdfDocs/QPA9127DataSheet.pdf) tabulates 19.5 dBm at 3.5 GHz; do not claim that value at 5.8 GHz. Independent 5.8 GHz qualification remains open |
| GALI-84+ RF output | max +15.5 dBm | [Typical 6 GHz OP1dB](https://www.mouser.com/datasheet/3/3705/1/GALI_84_.pdf), 25 C, 100 mA. Conditional: device needs 5.4-6.2 V, inconsistent with diagram's 5 V feed rail |
| ADL5380 LO input / four divider leaves | -6 to +6 dBm | [Table 1 LO operating drive](https://www.analog.com/media/en/technical-documentation/data-sheets/ADL5380.pdf), differential/balun interface |
| ADL5380 RF input | max +8.2 dBm | Same datasheet, typical input P1dB at 5800 MHz, 5 V, 25 C, ADJ open, LO 0 dBm |
| ADL5380 I/Q output | max 1 V differential peak | Same datasheet, 2 Vpp differential swing into 200 ohm; conditional on actual loading/common mode |
| THS4551 I/Q output | max 4.54 V differential peak | [5 V output swing table](https://www.ti.com/lit/ds/symlink/ths4551.pdf): 0.23 V headroom per output at 25 C. With VOCM 2.5 V, differential peak = 2*min(2.5-0.23,5-0.23-2.5). Load and common mode provisional; this is a static swing screen, not a distortion guarantee |

The saved TX attenuation values 10/27 dB continue to mean **effective total path loss**, including insertion loss. The PE43711 programmable range is 0-31.75 dB in 0.25 dB mode. Adding 1.25 dB insertion loss explains the maximum of 33 dB total; however the current datasheet specifies 2.4 dB typical (2.8 dB maximum) in the 4-6 GHz band at its 3.3 V test condition. Neither the digital command nor a verified 5.8 GHz insertion loss is inferred from the saved total. They need separate calibration before mapping simulator values into register settings. Insertion loss is not added a second time.

A passing signal-level check means the selected screen passes. Typical compression data and assumed load conditions remain conditional; a green check does not qualify supply bias, distortion, common mode, filters, leakage or hardware. GALI supply/bias is explicitly open. Passive stages and the TBD ADC have no invented manufacturer ratings; the ADC full-scale and signal threshold remain editable model requirements. Stage violations invalidate detection at the evaluated operating point but do not clamp the analytical signal or destroy the tolerance corridor.


## App editing update (2026-10-11, engine 1.3)

Design identity, block names, component part numbers, optional block notes, model values, numeric limits and numeric tolerances are editable in the GUI. Block references, limit source/conditions/notes, and tolerance source/evidence fields are removed from the GUI and HTML/Markdown reports for all blocks. Design settings select the FFT used by the summary. Each FFT owns its detection SNR threshold and has separate report results. With no FFT, detection is not evaluated. Legacy global threshold/timing migrate to block properties; legacy parameter notes become a block note. Manual parameter status and analysis-status lists are no longer needed.

The dedicated LO report was removed. LO graph connections and static operating checks remain available, but no manual role tags are required. This does not claim to model LO-induced phase noise or mixer gain changes. The properties pane now spans the full editor height and sits beside both the graph and plots. Main sections are always open.

Chirp duration is sweep duration; optional inter-chirp idle defaults to zero. The idle value currently changes repetition-time/velocity metrics only. Waveform samples omit the pause; the source help and generated model limitations state this explicitly.


## TX-to-RX leakage experiment (2026-10-11)

> [!warning] Corrected on 2026-12-29
> The first version applied 25 dB between the two antennas and then added both antenna gains (+12 dB each). That was only 1 dB between the antenna connectors, so RX looked heavily saturated. It also raised the receiver noise by about 10 dB.

The leakage path is now TX coupler output → TX-RX Isolation (35 dB) → RX Sum add_in, alongside Target → RX antenna → RX Sum rf_in → RX LNA. The isolation is what a VNA would measure between the two antenna connectors (minus S21), with both antenna gains already included. The RX Sum "Include added signal" switch disables the leakage for comparison. It is a zero-delay path.

The 35 dB is an estimate, not a measurement or an EM simulation. Expected: 30–45 dB; layout goal: 40 dB.

| Isolation, connector to connector | LNA input | ADC peak (limit 4.096 V) | Result at full TX power |
| ---: | ---: | ---: | --- |
| 20 dB | −19.4 dBm | 4.12 V | FDA and ADC overload |
| 25 dB | −24.4 dBm | 2.32 V | OK, 57% of the ADC range |
| 30 dB | −29.4 dBm | 1.30 V | OK, 32% |
| **35 dB** | −34.4 dBm | 0.73 V | OK, 18% |
| 40 dB | −39.4 dBm | 0.41 V | OK, 10% |

This is the far-target scenario (+0.6 dBm at the TX connector). The limit is about 20.5 dB. The close-target scenario transmits 17 dB less. The correction raised the SNR by about 10 dB. It is now 33.6 dB for the far target and 81.5 dB for the close target.

The complex waveforms add coherently and zero-delay leakage mixes to DC. The ADC waveform and Range FFT show the resulting signal, including ADC clipping. Stage limits use combined levels; target SNR and ADC sensitivity continue to use the desired rf_in component. Analytical corner reports use phase-averaged signal powers and independently summed noise; they do not predict analog distortion, leakage phase-noise skirts, DC cancellation or sidelobe-limited target detection.
