# Editing a design

The app is the editor for executable design values. Obsidian remains the source for engineering discussions and decisions.

- Design > Design settings edits name, revision, description and the FFT output used by the summary metrics. Name and revision appear in the window title.
- Block properties edit the block name, component part number, optional block notes, all model parameters, operating limits and tolerances. These identity and hardware fields are shared across scenarios.
- Each Range FFT block owns its Detection SNR threshold (dB). The report gives detection results for every FFT; the summary uses the selected FFT. No FFT means no evaluated detection output.
- Chirp Duration is sweep time. Inter-chirp idle is optional and defaults to zero. It currently affects repetition-time/velocity metrics only, not waveform samples. The source owns it.
- Operating-limit controls contain only unit, enabled bounds and min/max values. Block references, limit source/conditions/notes and tolerance source/evidence fields are omitted from the app and HTML/Markdown reports. Existing saved metadata remains loadable; numeric-only tolerances are valid. Typical compression/swing values are conditional screens.
- Tolerances are absolute bounded deviations, editable on the supported gain/loss/noise parameters. Reports evaluate all endpoint combinations and nominal, up to 14 varying parameters; passing counts are not probabilities.
- ADC minimum signal is in per-channel RMS LSBs; zero disables this engineering cutoff. Analytical SNR remains finite below the cutoff.
- LO connections remain ordinary graph connections. There is no dedicated LO report or required role metadata. Connected LO input limits remain ordinary operating checks. The main budget excludes dedicated LO branches by following mixer connections.
- Legacy analysis thresholds and idle timing migrate to the corresponding blocks. Legacy parameter notes/sources migrate into optional block notes. Per-parameter status lists and manually maintained analysis-status lists are no longer required.
- Temperature 290 K and RF reference 50 ohm are fixed model constants, not editable runtime inputs.

Descriptions and block notes wrap to their available width. Editable fields reflow on resize and after editing; display breaks are omitted when saving, while user-entered paragraphs remain. Select a scenario and use Edit scenario to rename it or delete it with confirmation. The base configuration cannot be renamed or deleted. Renaming preserves the scenario ID and overrides; saving the design stores the new name.

The app power-budget plots show signal and noise only. Operating-limit markers and their legend/hover entries appear in the HTML report plots. Limit editing and detection checks remain available.

The properties pane is full height, wider and resizable; parameter labels have more room and top-level sections are always open. The GUI renders at up to 60 FPS during interaction and 10 FPS after 0.5 seconds idle. Calculations and report sweeps run only on their existing actions.

JSON results retain complete input snapshots and hashes. HTML shows simulation input values without the removed optional metadata. Never edit generated outputs as design inputs. Numeric output is a model prediction; supply/bias, matching, loading, leakage, common mode and measured component behavior still need hardware qualification.


# TX-to-RX leakage experiment

The FunRad preset includes two new block instances: TX-RX Leakage (an Attenuator with 25 dB positive loss) and RX Sum (the new RF Sum block). TX antenna output fans out to Target and the leakage attenuator. The echo enters RX Sum rf_in, leakage enters add_in, and rf_out feeds RX antenna. This models coupling before the RX antenna gain. It is an ideal signal summation, not a physical power splitter/combiner.

Toggle Include added signal in RX Sum to compare a scenario without leakage. Attenuation is entered as positive loss: 25 means -25 dB transfer. A direct TX copy has zero propagation delay and produces DC after ideal downconversion. No automatic DC removal is applied. All saved scenarios are retained.

Waveforms are added coherently; sample grids must match. Phase-averaged analytical powers and independent noise powers are used for report corners. The rf_in desired power is tracked separately through the chain for target SNR and ADC sensitivity, while operating-limit checks use total signal levels. ADC plots use actual clipped samples. Analog compression distortion, leakage phase-noise skirts, DC cancellation and FFT sidelobe effects on automatic target detection are not modeled analytically.

Physics regression tests use the frozen pre-leakage reference_reva.toyradar fixture so user edits to the working preset do not change the historical reference cases. Leakage tests separately validate the working preset and its active branch.
