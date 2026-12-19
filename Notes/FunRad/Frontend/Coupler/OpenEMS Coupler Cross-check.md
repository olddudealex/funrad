---
title: OpenEMS Coupler Cross-check
---

# OpenEMS coupler cross-check

**The coupon was measured without a lid.** The current comparison therefore uses open radiation boundaries in both solvers. Historical EMerge design sweeps used a **2.5 mm PEC lid**; those curves are explicitly labelled as boxed results below.

## 1. Common geometry and material

The exact original comb polygons are reused: 0.37 mm strip width, 0.13 mm gap, 5.10 mm uniform coupled section, 35 µm top copper and 0.2104 mm to L2. No SMA launches, solder mask or fitted hardware errors are added to these core simulations. All S-parameters are referenced to **50 Ω**.

![No lid: radiation boundaries replace the old conducting cover](assets/openems_checks/unshielded_boundaries.png)

| Setting | No-lid comparison |
|---|---|
| Bulk εr | 4.8 in both |
| Top copper / ground | PEC in both |
| Dielectric loss | Constant conductivity 0.03097618 S/m in both |
| Equivalent loss tangent | 0.020 at 5.8 GHz; varies as 1/f |
| Air region | y=±8 mm; upper boundary z=8 mm; no PEC lid or side walls |
| openEMS outer absorption | PML; uniform 6 mm port tails; probes at original core ends |
| EMerge outer absorption | First-order radiation BC on air; outgoing-wave impedance on exposed substrate edges; WavePorts at core ends |

**The physical environment is open in both; the numerical absorbers and port terminations differ.** This is not a claim that a finite radiation boundary and PML have identical errors. EMerge's 8 mm top boundary is an absorber, not a metal cover. The original 2.5 mm box is not used as the measurement reference.

The EMerge modal apertures remain 1.85 mm wide and 2.5 mm high at the two ends. Their outer edges truncate the mode calculation; **there is no PEC lid at that height over the coupler**, and the end faces outside the apertures are absorbing. This separates port dimensions from a physical shielding cover. The no-lid EMerge check directly solves the target-band edges and centre; it is not extrapolated across the 1 GHz plot.

![Material estimate from measured line delay](assets/openems_checks/material_evaluation.png)

At 5.8 GHz, the latest 90/10 mm line pair gives **εeff≈3.451**, mapping to **bulk εr≈4.82** in the saved 2-D model. The 40/10 pair gives **3.513 → 4.92**. The longer pair is less sensitive to a fixed launch phase error; 4.8 remains the working value. This is a geometry-dependent material estimate.

## 2. Corrected probes and four-port reconstruction

![Straight-line validation](assets/openems_checks/straight_probe_validation.png)

The corrected current contour encloses the entire copper, z=−0.01753…+0.05250 mm. The straight-line check gives **48.46 Ω in openEMS / 47.93 Ω in EMerge**, versus the erroneous old **79.96 Ω**. Straight-line S21 agrees within **0.01 dB at 5.8 GHz**. This control validates the readout on a uniform line; it does not establish coupler convergence.

For openEMS, two independent excitations and the verified 180° copper/grid rotation supply four independent columns. With all incident and outgoing waves retained,

$$B=SA,\qquad S=BA^{-1}.$$

This removes unwanted incident waves at the other ports. It does not impose separate x/y mirror symmetry.

## 3. No-lid results: the measurement reference

![Unshielded S-parameter comparison](assets/openems_checks/unshielded_coupler_sparameters.png)

| At 5.8 GHz, P1 driven | openEMS, no lid | EMerge, no lid |
|---|---:|---:|
| S11 | -32.87 | -39.21 |
| S21 | -0.38 | -0.41 |
| S31 | -16.16 | -15.10 |
| S41 | -36.74 | -37.30 |
| Directivity | 20.59 dB | 22.20 dB |

The P1 minimum over 5.725–5.875 GHz is **19.63 dB** in openEMS and **22.03 dB** in EMerge. These remain simulated core values, not corrected measurements.

## 4. Why were the slopes opposite?

![No-lid and controlled closed-box directivity](assets/openems_checks/unshielded_directivity.png)

| Model | D at 5.8 GHz, dB | Slope in target band, dB/GHz |
|---|---:|---:|
| openEMS · no lid, PEC copper | 20.59 | -12.8 |
| EMerge · no lid, PEC copper | 22.20 | +2.1 |
| openEMS · 2.5 mm PEC lid | 18.65 | -10.6 |
| EMerge · 2.5 mm PEC lid, PEC copper | 23.86 | +2.6 |
| EMerge · old 2.5 mm lid, finite Cu | 25.44 | +5.2 |
| openEMS · Mur boundary control | 20.57 | -12.8 |

Slope is a straight-line fit to directly computed samples in 5.725–5.875 GHz; a positive value means D rises with frequency.

The closed-box control uses identical core walls and apertures, PEC copper and the same dielectric conductivity. It still gives **-10.6 versus +2.6 dB/GHz**. Thus the original loss/boundary mismatch was not, by itself, the explanation. **The PML baseline and native EMerge still have opposite slope signs.** Removing the lid and matching the loss law has not resolved that difference.

### Match the first-order radiation treatment

One additional openEMS control changes **only** the top and side absorbers from PML to **Mur**. Geometry, grid, losses, source pulse and current probes are unchanged. Both use a first-order outgoing normal-wave approximation; their discretizations and oblique-wave reflections need not be identical. The feed termination methods still differ.

At 5.8 GHz the Mur control gives **20.57 dB**, compared with **20.59 dB for PML** and **22.20 dB for EMerge**. Its target-band slope is **-12.8 dB/GHz**. It retains the decreasing slope; changing the openEMS absorber does not remove the reversal. The PML result is retained explicitly; no control is selected merely because it agrees better.

The brown Mur curve is also shown in the measurement overlays as a boundary control. [Complex Mur-control S](assets/openems_checks/mur_openems_network50.npz).


Directivity depends on a small residual after cancellation:

$$r(f)=S_{41}/S_{31},\qquad D(f)=-20\log_{10}|r(f)|.$$

![Complex leakage: the two models predict different cancellation residuals](assets/openems_checks/unshielded_complex_leakage.png)

At 5.8 GHz the residual phase is **18.9° in PML openEMS** and **-179.9° in native EMerge**. These residuals have opposite real signs. EMerge moves towards the cancellation zero as frequency rises; PML openEMS moves away. **This shows why the original curves have opposite slopes.** The Mur control tests one source of the displaced cancellation. The through and coupled phases differ by only about 5°, so a common delay offset does not explain the roughly 160° leakage-phase difference. The local V/I diagnostic below also retains the opposite residual sign.

Agreement in the much larger through signal does not ensure agreement in this residual. The saved EMerge edge-refinement control shifts D by about 1.5 dB at 5.8 GHz while retaining a positive slope. Apart from the boundary contribution tested above, the contributions of Cartesian geometry representation, field discretization and port extraction/termination have **not** been separated.

The 0.10 mm comb fingers span only five 20 µm cells. The present FDTD grid does not enforce the recommended conductor-edge placement everywhere; [openEMS documents the sensitivity of microstrip impedance and propagation to edge placement](https://docs.openems.de/en/latest/concepts/mesh.html). This is a concrete remaining numerical difference, not evidence that the hardware comb failed.

## 5. Port-readout diagnostic

![Modal versus local V/I extraction](assets/openems_checks/unshielded_port_readout.png)

The EMerge fields are also integrated along the same voltage path and full-thickness current contour used in openEMS. With currents defined into the core,

$$a=(V+50I)/2,\quad b=(V-50I)/2,\quad S=BA^{-1}.$$

This gives P1 directivity **20.57, 20.69, 20.78 dB** at 5.725, 5.8 and 5.875 GHz. It changes only the readout of the same fields, not the geometry, material or fit. It shifts the centre result by about 1.5 dB but **retains the positive slope**. A separate local-integration line check differed by 0.12 dB in S21 from the validated line result, so this is a diagnostic, not a more accurate replacement chosen because it agrees at 5.8 GHz.

## 6. Measurements and future shielding

The no-lid curves are overlaid on the [archived November comparison](Archive/Coupler%20Measurement%20Comparison.md) and the [December H/V extraction](Coupler%20Connector%20De-embedding.md#3-results). Legends name **EMerge** and **openEMS**, with no-lid versus historical boxed conditions. Measured-data fits are unchanged. Raw measurements include the long feeds and SMA launches; common-launch core estimates retain their stated assumptions.

The earlier 2-D lid-height check concerns a uniform coupled cross-section. Its small change in modal impedance/coupling does not prove that the full compensated coupler's isolation is unchanged. The earlier conclusion that no 3-D enclosure check was needed has been removed. A future lid above 2.5 mm is not modelled as 2.5 mm by default: its actual height and walls need to be specified.

## Reproduce

`Frontend/emerge`: `python -m half_wave.openems_open_reference --solver corvid --target-only --abc-order 1 --case unshielded_wave_target` (no-lid comb). `Frontend/openems`: `python -m coupler.unshielded_report`. Measurement overlays: `python -m reports.coupler_measurements`, `python -m reports.coupler_deembed_ranges`, `python -m reports.coupler_new_session_report`, using the EMerge environment.

[Numerical comparison and source hashes](assets/openems_checks/unshielded_comparison.json) · [openEMS complex S](assets/openems_checks/unshielded_openems_network50.npz) · [EMerge complex S](assets/openems_checks/unshielded_emerge_network50.npz) · [Closed-box diagnostic](assets/openems_checks/matched_comparison.json).
