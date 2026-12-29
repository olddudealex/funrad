# openEMS cross-check: original comb coupler

**Measurement reference: no lid.** The completed openEMS case
`coupler_closed_probe_20um` already uses open PML boundaries; “closed probe”
means a closed current-integration loop, not a closed enclosure. The later
`coupler_boxed_PEC_20um` case is a diagnostic control only. Historical EMerge
models had a 2.5-mm PEC lid; the new unshielded EMerge case removes it.

Regenerate the current no-lid comparison with
`python -m coupler.unshielded_report` after completing
`python -m half_wave.openems_open_reference` in the EMerge environment.
It also publishes the no-lid matrices consumed by the measurement plots.
The EMerge radiation boundary and openEMS PML are different numerical
approximations of the same open environment; they are not claimed identical.

The **Mur control** changes only openEMS's top/side absorption to first-order
radiation, for comparison with EMerge's first-order radiation boundary:

```powershell
.\.venv\Scripts\python.exe -m coupler.matched_pipeline --environment mur
# If the two drives were launched independently, collect without a new solve:
.\.venv\Scripts\python.exe -m coupler.matched_pipeline --environment mur --collect-only
# Or wait for both, verify identical inputs, and rebuild all local comparisons:
.\.venv\Scripts\python.exe -m coupler.finish_mur
```

Its case is `coupler_mur_PEC_20um`. The PML baseline remains a separate curve;
Mur is labelled as a boundary control in measurement plots. Both retain 20 µm
cells at combs/bends. On hybrid Windows CPUs, the Mur driver can select
performance cores for its own process. Runtime affinity/scheduling records
are stored with the case; they do not change simulation time or field settings.

## Current validated workflow

The finite-thickness current-probe fix passed the straight-line control:
**48.46 Ω** versus **47.93 Ω in EMerge**, compared with **79.96 Ω from the
old contour**, at 5.8 GHz. Reconstructed S21 is **−0.432 / −0.440 dB**.
The control's EMerge reference has the same 35 µm PEC copper and dielectric
loss at 5.8 GHz.

| Case | Meaning |
|---|---|
| `baseline_20um` | Cancelled slow uniform-grid run |
| `optimized_20um_broad3GHz` | Completed first run; old current contours, provisional output ratios |
| `straight_closed_probe` | Passed line control; closed and legacy probes sample the same fields |
| `coupler_closed_probe_20um` | Corrected P1/P2 drives; full four-port reconstruction |
| `coupler_boxed_PEC_20um` | Matched EMerge PEC box / port apertures and dielectric conductivity; corrected P1/P2 drives |

```powershell
# First run a fresh straight-line control (existing results are protected).
.\.venv\Scripts\python.exe -m coupler.model --run --geometry line --threads 8 --case straight_closed_probe --pulse-bandwidth-ghz 3

# Validate it, then compute the corrected coupler and comparison report.
.\.venv\Scripts\python.exe -m coupler.validation_pipeline
```

The pipeline uses two independent excitations and the copper/grid's verified
180° rotational symmetry (P1↔P4, P2↔P3). It constructs all four incident and
outgoing vectors and solves **S=B A⁻¹** at 50 Ω. This accounts for unintended
incoming waves. It does not impose mirror symmetry about either individual
axis. Tests check the actual copper symmetry and recover a known network
with deliberately nonzero incident waves at other ports.

Current logs: **`validation-pipeline.log`** and **`validation-report.log`**.
The Obsidian page is
`Notes/FunRad/Frontend/Coupler/OpenEMS Coupler Cross-check.md`; it currently
contains the line/material results and updates when the coupler finishes.
Plot regeneration: `python -m coupler.validation_report`. Material inference:
`python -m coupler.material_evaluation`. Numerical checks:
`python -m unittest discover -s tests`.

## Matched loss and boundary comparison

The original corrected comparison used different outer boundaries. The boxed
experiment uses the same physical PEC enclosure and apertures as EMerge:
13.113036 × 6.870 mm core, ground at z=−0.2104 mm, lid at z=2.5 mm,
four 1.85-mm apertures. openEMS extends these apertures as PEC-walled guides
to PML; EMerge uses WavePorts at the aperture planes. The numerical port
termination methods differ, while the core boundaries and guide sections match.
Both use 35 µm PEC top copper and constant dielectric conductivity equivalent
to tanδ=0.020 at 5.8 GHz. Copper loss is deliberately absent in both.

```powershell
# From Frontend/emerge, using its own environment:
.\.venv-emerge3\Scripts\python.exe -m half_wave.openems_box_reference

# From Frontend/openems:
.\.venv\Scripts\python.exe -m coupler.matched_pipeline
.\.venv\Scripts\python.exe -m coupler.matched_report
```

`matched_report` keeps the earlier mismatched curves as diagnostic references
and publishes compact complex matrices for measurement overlays. Regenerate
these from `Frontend/emerge`, without repeating fits or EM solves:
`python -m reports.coupler_measurements`,
`python -m reports.coupler_deembed_ranges`, then
`python -m reports.coupler_new_session_report`.
These scripts write figures and numbers only; the notes are written by hand. The legends name EMerge and openEMS explicitly.

**Material:** both solvers currently use bulk **εr=4.8**. The latest measured
90/10 and 40/10 mm phase ratios give εeff≈3.451/3.513; the saved 2-D model
maps these to bulk εr≈4.82/4.92. The simulation value remains 4.8, with more
weight given to the longer line pair. These are geometry-dependent estimates.

## Original preview and first-run commands

Run these commands in **PowerShell**, from `C:\Fun\ToyRadar\Frontend\openems`.
The isolated environment uses the Python 3.11 wheels supplied with
`C:\Fun\openEMS`. It does not alter the EMerge environments.

```powershell
.\.venv\Scripts\python.exe -m coupler.model --preview --mesh-profile optimized --pulse-bandwidth-ghz 3
```

This opens **AppCSXCAD**, the native openEMS geometry/grid viewer. It does not
run FDTD. Use **xy** for a top view, **PP** for parallel projection, and the
mouse wheel to zoom. **Grid opacity** and **xy plane** control the displayed
grid plane. The viewer stays open after Python exits.

```powershell
# Generate XML and metadata without opening a window.
.\.venv\Scripts\python.exe -m coupler.model --build-only

# Explicit FDTD run, after inspecting the preview.
.\.venv\Scripts\python.exe -m coupler.model --run --threads 8 --case optimized_20um_broad3GHz --mesh-profile optimized --pulse-bandwidth-ghz 3 --postprocess
```

Each case directory must be empty before a run. Native port time histories and
the complex incident/reflected waves are retained in `coupler/results/`.

```powershell
# Process completed results, or wait for the running case to finish.
.\.venv\Scripts\python.exe -m coupler.postprocess --case optimized_20um_broad3GHz --wait
```

The first provisional run is logged in **`run-optimized-p1.log`**. Its `--postprocess`
option wrote `RESULTS.md`, two comparison plots and
`summary.json` in `coupler/results/optimized_20um_broad3GHz/p1_step0.02/`
after completion. The validated workflow above supersedes its provisional
S-parameter extraction.

The earlier uniform run in `coupler/results/baseline_20um/p1_step0.02/`
was **stopped at the user's request**, after 34,569 logged timesteps / about
24 minutes. Its partial time histories, metadata, source snapshot and
`run-p1.log` are preserved. It produced no accepted frequency-domain result.

To inspect the optimized setup in native AppCSXCAD:

```powershell
.\.venv\Scripts\python.exe -m coupler.model --preview --mesh-profile optimized --pulse-bandwidth-ghz 3
```

| File | Purpose |
|---|---|
| `coupler/copper_outline.json` | Exact 14 saved R058 copper polygons; original source and SHA-256 |
| `coupler/model.py` | Materials, copper, ground, port tails, native MSL ports, preview/run entry point |
| `coupler/mesh.py` | Cartesian mesh, explicit grading and spacing checks |
| `coupler/build/comb_coupler.xml` | Native AppCSXCAD preview |
| `coupler/build/model.json` | Geometry, mesh, ports and version metadata |

## First model

- Original 5.10 mm compensated coupled section; width/gap **0.37/0.13 mm**.
- Original copper outline, including 45° fanouts and both interdigital combs.
- **εr=4.8**, dielectric height **0.2104 mm**, top copper **35 µm**; continuous L2.
- Finite-thickness **PEC** metal for the first independent check. Copper loss
  is omitted in this baseline. Dielectric loss is represented by conductivity
  **0.030976 S/m**, giving tanδ=0.020 at 5.8 GHz. Thus tanδ varies as 1/f.
- No SMA launches, coupon's long feeds, soldermask or shield can.
- Four native openEMS **microstrip ports**, with 6 mm uniform extensions into
  the absorbing boundaries. Their measurement planes are at the original
  FEM end planes, **x=0 / 13.113036 mm**. P1/P2 are the upper line;
  P3/P4 the lower line. First run excites P1.
- The grounded dielectric slab extends across the lateral simulation box;
  its edges are absorbed. This approximates a large PCB ground/substrate,
  rather than adding a small artificial board edge next to the comb.
- PML on x/y/top, PEC at the L2 plane. Open space above, rather than a metal lid.

The **20 µm** x/y grid around both combs and all bends resolves a 0.10 mm
finger/gap with about five cells. The fine x intervals are **1.40–4.12 mm**
and their mirror at the other end. Along straight sections, x cells grow
smoothly up to **100 µm**. The transverse y grid and copper/substrate z
grid are unchanged. The optimized model has **484 × 208 × 42 = 4,228,224
cells**, versus 6,849,024 in the stopped uniform run. Adjacent cell sizes
grow by at most 1.35; the grid is mirrored about the core's x/y symmetry
planes. Checks: `python -m unittest tests.test_mesh`.

The Gaussian pulse remains centred at **5.8 GHz**; its native bandwidth
parameter is **3 GHz**, increased from 1 GHz. Its duration is about three
times shorter. The analysed band remains **5.3–6.3 GHz**, including the
5.725–5.875 GHz target band. The decay criterion remains 1e-5; the broader
pulse does not force an early stop before fields decay.

The 45° boundaries are still represented on a Cartesian grid. This remains
a first cross-check, rather than an established mesh-convergence result.

The installed engine is **openEMS 0.0.36 / CSXCAD 0.6.3**. All post-processing
uses 50 Ω power-wave references. Results must be compared with the FEM with
these metal, boundary and reference-plane differences recorded.

Native port setup follows the installed
`C:\Fun\openEMS\python\Tutorials\MSL_NotchFilter.py`.
