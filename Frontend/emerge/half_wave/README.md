# Half-wave FR-4 coupler — EMerge 3 study

## Short report, 26 December 2026

`Half-wave Coupler Design.md` in the vault is now a short, hand-written page. Its runs come from `half_wave.plain`
(rough copper, nickel, etching, Dk; results in `results/plain`), its numbers and plots from `reports.half_wave_report`.
The long page of the December study is in `Archive/Half-wave Coupler Design full version.md`; `report.py`,
`unshielded_update.py` and `check_results.py` now point there.

## Current no-lid comparison

The coupon measurements had **no lid**. The original `run.py` campaign used
a 2.5-mm PEC enclosure; its dense sweeps are retained as design history.
The current no-lid checks keep the copper outline and use absorbing boundaries:

```powershell
.\.venv-emerge3\Scripts\python.exe -m half_wave.openems_open_reference --solver corvid --target-only --abc-order 1 --case unshielded_wave_target
.\.venv-emerge3\Scripts\python.exe -m half_wave.openems_open_reference --half-wave --solver corvid --abc-order 1
.\.venv-emerge3\Scripts\python.exe -m half_wave.unshielded_update
```

These are three directly solved frequencies: 5.725, 5.8 and 5.875 GHz.
The upper air boundary is 8 mm above the PCB and **absorbing**. The modal
apertures are 2.5 mm high at the ends; they do not form a conducting cover.
`comb_geometry.py` / `geometry.py` separate `air` from `port_height`.

| Case / script | Status and purpose |
|---|---|
| `unshielded_wave_target` | Native WavePort no-lid comb; current comparison reference, PEC copper and conductive FR4 |
| `halfwave_unshielded_finiteCu` | No-lid half-wave boundary check; finite copper |
| `openems_box_PEC_conductive_FR4` | Completed boxed diagnostic, same loss law as openEMS; not the measurement environment |
| `openems_unshielded_PEC_conductive_FR4` | Aborted order-2/tall-port/direct-solver attempts; not used in plots |
| `openems_vi_reference.py` / `unshielded_vi_line` | Experimental local-integration control; not used as the coupler prediction |

The accepted no-lid run uses the first-order radiation boundary and CORVID.
Order-2 radiation runs converged slowly; the direct-solver attempt exhausted
workstation RAM. No partial values from those attempts enter the plots.

## Historical boxed study

Run all commands from `Frontend/emerge` in **Windows PowerShell**. Activation is
optional: the explicit interpreter below selects the correct environment.

```powershell
# Install once (Python 3.11):
.\.venv\Scripts\python.exe -m venv .venv-emerge3
.\.venv-emerge3\Scripts\python.exe -m pip install -r half_wave/requirements.txt

# Current εr=4.8 geometry and wider WavePort planes; no EM solve:
.\.venv-emerge3\Scripts\python.exe -m half_wave.run preview_current --mesh

# Eleven directly solved frequencies, 5.725–5.875 GHz:
.\.venv-emerge3\Scripts\python.exe -m half_wave.run repeat_current --solve --points 11 --images

# Targeted trace-edge check at the band edges and centre:
.\.venv-emerge3\Scripts\python.exe -m half_wave.run repeat_edges --mesh-level wave_refined --solve --points 3

# Run the recorded validation cases sequentially, then regenerate the page:
.\.venv-emerge3\Scripts\python.exe -m half_wave.validate
.\.venv-emerge3\Scripts\python.exe -m half_wave.report
.\.venv-emerge3\Scripts\python.exe -m half_wave.check_results
```

The original `.venv` remains on EMerge 2.8.9 for the historical comb and coupon
studies. EMerge 3 changed PCB layer indices and port definitions; the new study
has its own driver rather than silently changing old experiments.

| File | Responsibility |
|---|---|
| `geometry.py` | Trace width, gap, coupled length, 45° fanouts, FR-4, L2, box and physical port numbering |
| `run.py` → `MESHES` / `mesh()` | Global resolution, trace surfaces, trace edges, substrate and port mesh |
| `run.py` → `main()` | Second-order FEM, CORVID/SPARTA, 8 CPU threads, 11-point sweep, provenance and raw S |
| `analytical.py` | Extract modal properties with the existing 2-D solver; scan length across the whole band |
| `mode_fields.py` | Electrostatic illustrations for this geometry |
| `material_screen.py` | Compare the single-line model with existing measured phase estimates |
| `validate.py` | Current wide-port, mesh, feed-distance, material and solver checks |
| `study.json` | The current nominal case and its controls; this selects the report inputs |
| `data.py` | Saved-data summaries, current catalogue and Touchstone export |
| `deembed.py` | Remove the explicitly simulated extra uniform feed from all four ports |
| `comb_geometry.py` | Import the exact original R058 comb copper polygons into EMerge 3 |
| `validate_comb.py` | Original-comb εr=4.8 sweep, εr=4.4 control, port/edge checks and PEC control |
| `comb_report.py` | Original-comb results, historical comparison and measured-data overlay |
| `plots.py` | Scientific plots from saved data; writes to the Obsidian assets folder |
| `report.py` | Rebuild the Obsidian page, run catalogue, Touchstone exports and figures |
| `environment-lock.txt` | Exact installed versions, including EMerge 3.0.10, SPARTA 0.3.9 and CORVID 0.5.3 |
| `results/<case>/` | Per-run metadata, small complex S arrays, field samples and regenerable mesh |

**Port roles differ from the old comb design:** P1 is input, P2 through, P3
near-end isolated, P4 far-end forward-coupled. Forward directivity is
`S41_dB − S31_dB`. Physical positions have not been renumbered.

Current defaults: **εr=4.8, 13.5 mm coupled length, 6 mm feed spacing,
3 mm straight feeds and 5 mm wide port faces**. The report uses EMerge 3's
`WavePort(number_of_modes=1)`, which passes the uncapped lossless line and
four-port energy checks. `--port-kind modal` is retained only for reproducing
the legacy-port control. S-entry caps, column caps and forced reciprocity are
disabled for new solves; failed energy balance is not repaired by scaling S.

WavePort creates dense boundary terms. Use `wave_baseline` (default) or
`wave_refined` on this 32 GB workstation; the historical 0.16 mm port-face
mesh exhausted RAM in a dense WavePort test. `wave_port_refined` changes only
the face target to 0.28 mm for a central-frequency check. Mesh targets and
actual element counts are recorded with every result.

Use a new case name for a changed geometry or mesh. Completed result files are
protected against overwrite. Each result JSON records the actual solver,
frequency list, mesh, material inputs, timing, memory and numerical checks.
`config.json` describes the most recent invocation; use the result-specific JSON
for the provenance of an existing NPZ. Large `.msh` files and native EMerge
working directories are ignored; the raw S matrices are retained. Historical
εr=4.4/narrow-port cases retain their original source snapshots and are not
silently rerun using the new defaults.

To reproduce the original-comb rerun without changing its copper outline:

```powershell
.\.venv-emerge3\Scripts\python.exe -m half_wave.validate_comb
.\.venv-emerge3\Scripts\python.exe -m half_wave.report
```

It imports `results_redesign/final51_copper9_e61849bc8c/layout.json` and records
its SHA-256. Original comb roles are P3 coupled / P4 isolated, so directivity
is **S31 − S41**. Its original 2.5 mm feed spacing restricts non-overlapping
faces to below 2.5 mm: the nominal 1.85 mm face is checked at 2.30 mm. The
half-wave geometry keeps its own wider feeds and opposite coupled-port role.

`comb_loading.py` adds the measured complex loads and empirical access-feed
loss/phase to the new core. It also samples passive reciprocal launch mismatch
at 10/15/20/25 dB return loss with independent phases (512 cases, fixed seed).
These are sensitivity cases, not uniquely extracted connector networks. Load a
was the calibration standard and is assumed ideal. The report generator saves
the values, assumptions and measurement hashes in `comb_loading_metrics.json`.

Analytical figures can be regenerated independently of FEM:

```powershell
.\.venv\Scripts\python.exe -m half_wave.analytical
.\.venv\Scripts\python.exe -m half_wave.mode_fields
.\.venv-emerge3\Scripts\python.exe -m half_wave.plots
```
