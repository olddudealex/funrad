---
title: Radar performance — interactive reports
---

These standalone HTML reports open in a browser and work offline. They explain model assumptions and limitations; they are not measured hardware specifications.

- [TX–RX leakage and calibration](leakage.interactive.htm): DAC cancellation, finite observation, noise, calibration drift, and range-estimation error. Signal levels come from the 29 December 2026 simulator snapshot, with the corrected leakage path (35 dB between the antenna connectors, an estimate).
- [PLL phase noise — first draft](pll-phase-noise.interactive.htm): supplied PLLatinum Sim curve, shared-LO correlation, leakage/target phase-noise skirts, and a band-limited noise-margin study, with derivations.
- [Coupled lines — length, speed and direction](coupled-line-length.interactive.htm): why a coupler couples backwards at a quarter wavelength and forwards at a half wavelength, with sliders and derivations. Ideal lossless lines, no field simulation.

The PLL export is total output phase noise at 5.8 GHz, confirmed by the user on 8 November 2026. Its text file has no headers; that confirmation supplies the trace metadata.

The reports are generated from `Reports/` in the repository. The HTML assets live here so Obsidian notes can link to them and Quartz can publish them. Do not edit copies in the generated `docs/` directory.
