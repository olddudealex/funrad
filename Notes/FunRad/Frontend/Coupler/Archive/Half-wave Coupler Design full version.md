---
title: Half-wave Coupler Design - full version
---

> Archived on 2026-12-26. The short, current version is [Half-wave Coupler Design](../Half-wave%20Coupler%20Design.md).

**Boundary correction:** the original 3-D sweeps on this page used a PEC lid 2.5 mm above the PCB. The measured coupons had no lid. The unshielded rerun below supersedes that boundary assumption; the earlier plots remain labelled as boxed design results.

**FR-4 / 7628, εr=4.8, 5.725–5.875 GHz.** The three directly solved **no-lid** frequencies give **23.0–30.2 dB forward directivity**, **-22.10…-21.86 dB coupling**, and **-0.65…-0.65 dB through transmission** in the updated EMerge model. All four ports are referenced to **50 Ω**.

## Unshielded update — current measurement environment

**No metal lid or side walls are present.** The top and lateral air boundaries are absorbing, 8 mm above/beside the PCB centre. The copper shape, εr=4.8 and copper conductivity 5.8×10⁷ S/m are retained; the substrate/ground domain is widened to 16 mm. The dielectric uses constant conductivity equivalent to tanδ=0.020 at 5.8 GHz. Four 5.0-mm WavePorts are retained at 6-mm feed spacing; their 2.5-mm height is a numerical aperture, not a metal cover. The field basis remains second order. This boundary check directly solves **5.725, 5.8 and 5.875 GHz**.

![Half-wave no-lid S-parameters](../assets/half_wave/unshielded_sparameters.png)

![Half-wave no-lid directivity](../assets/half_wave/unshielded_directivity.png)

| At 5.8 GHz | No-lid EMerge, dB |
|---|---:|
| S11 | -34.30 |
| S21 | -0.65 |
| S31 | -47.80 |
| S41 | -21.98 |
| Directivity S41 − S31 | 25.82 |

At these three directly solved frequencies the no-lid design gives **23.0–30.2 dB forward directivity** and **-22.10…-21.86 dB coupling**. Here **P4 is coupled and P3 isolated**, as in the original half-wave design. The comb's physical port numbering is different; see [[OpenEMS Coupler Cross-check]].

The old boxed curves below are design history. They no longer represent the unshielded measurement setup. A future shield should use its actual height and wall positions, rather than assuming a 2.5-mm lid or treating every taller cover as negligible.

[Numerical summary](../assets/half_wave/unshielded_metrics.json) · [Complex 50 Ω S](../assets/half_wave/unshielded_network50.npz). Reproduce with `python -m half_wave.openems_open_reference --half-wave --solver corvid --abc-order 1`, then `python -m half_wave.unshielded_update`.

The earlier figures in sections 1–8 used a 2.5 mm PEC lid and remain as design history.

## 1. Material assumption: start from the coupon

The [straight-line measurements](../../Coupon/12_LINE_PARAMETERS_AND_MASK.md) give **εeff ≈ 3.34–3.45**. At the measured geometry—0.37 mm width, 35 µm copper and 0.2104 mm to L2—the single-line 2-D model gives **εeff = 3.439 for bulk εr = 4.8**. We use **4.8 as the working design value**, then check 4.7 and 4.9 with the same physical coupler.

![Measured delay and the material assumption](../assets/half_wave/material_fit.png)

JLCPCB [lists 4.4 for 7628 prepreg](https://jlcpcb.com/impedance), which explains the historical starting value. The manufactured coupon's delay is more relevant to this design. Fitting εr to delay is not an independent measurement of bulk Dk; line geometry and residual launch error also enter the fit. Tanδ remains **0.020** as a modelling assumption; it has not been separately fitted to the measured loss.

## 2. Why a half-wave section can work without combs

The two strips support even and odd modes, with different dielectric filling and propagation speeds. The cross-section is solved with FR-4 and again with air, for each mode:

$$
Z_m=\frac{1}{c\sqrt{C'_m C'_{m,\mathrm{air}}}},\qquad
\varepsilon_{\mathrm{eff},m}=\frac{C'_m}{C'_{m,\mathrm{air}}},\qquad m=e,o.
$$

![Even and odd potentials at εr = 4.8](../assets/half_wave/mode_fields.png)

At **εr = 4.8**, the 5 µm-grid extraction gives **Ze = 49.73 Ω**, **Zo = 45.89 Ω**, **εeff,e = 3.5812**, **εeff,o = 3.2587**. These four values belong to the same geometry; they are not independent slider settings. See the [2-D method and derivation](../Quasi-static%202-D%20Solver.md).

For a uniform lossless modal line, let $\theta_m=2\pi fL\sqrt{\varepsilon_{\mathrm{eff},m}}/c$ and $r_m=Z_m/50\,\Omega$. Then:

$$
Q_m=2\cos\theta_m+j(r_m+r_m^{-1})\sin\theta_m,\qquad
T_m=\frac{2}{Q_m},\qquad
\Gamma_m=\frac{j(r_m-r_m^{-1})\sin\theta_m}{Q_m}.
$$

The physical ports follow by adding and subtracting the modes:

$$
S_{11}=\frac{\Gamma_e+\Gamma_o}{2},\quad
S_{21}=\frac{T_e+T_o}{2},\quad
S_{31}=\frac{\Gamma_e-\Gamma_o}{2},\quad
S_{41}=\frac{T_e-T_o}{2}.
$$

Near a mean half-wavelength, the modal reflections can nearly cancel at the **near end, P3**, while their different transmission phases produce coupling at the **far end, P4**. Thus **P4 samples forward power and P3 samples reverse power**. Physical port numbering is unchanged from the comb board; the coupled and isolated roles are reversed.

$$
D_{\mathrm{forward}}=20\log_{10}|S_{41}/S_{31}|,\qquad
D_{\mathrm{reverse}}=20\log_{10}|S_{32}/S_{42}|.
$$

Reference: Pozar, [*Microwave Engineering*, 4th ed., Chapter 7](https://bcs.wiley.com/he-bcs/Books?action=chapter&bcsId=6874&chapterId=74182&itemId=0470631554), with standard two-port conversion from Chapter 4. The [interactive modal model](../../../Reports/coupled-line-length.interactive.htm) uses the same modal decomposition.

The uniform lossless model gives a mean half-wave length of **13.979 mm**. A scan of 2,001 lengths, scored by the worst directivity across the whole 150 MHz band, selects **14.365 mm**. This is a starting estimate for a uniform section, not the predicted optimum of the fanout-inclusive FEM geometry.

![Analytical length scan at the same εr = 4.8](../assets/half_wave/analytical_length_map.png)

## 3. Physical geometry and reference planes

![Actual copper outline and port locations](../assets/half_wave/layout.png)

![Actual three-dimensional FEM geometry](../assets/half_wave/geometry.png)

| Parameter | Current model |
|---|---:|
| Uniform coupled length | 13.500 mm |
| Trace width / edge gap | 0.37 / 0.60 mm |
| Feed centre spacing | 6.00 mm |
| Straight feed before each fanout | 3.00 mm |
| Port face width | 5.00 mm |
| Air above the substrate | 2.50 mm |
| Top copper / dielectric to L2 | 35 µm / 0.2104 mm |
| Bulk εr / tanδ | 4.8 / 0.020 |
| Copper conductivity | 5.8 × 10⁷ S/m; smooth copper |
| Full board/box footprint | 24.837 × 12.370 mm |

The two traces have identical 45° fanouts, without combs or intermediate jogs. L2 is continuous. Copper is orange, dielectric green, L2 blue-grey and the port planes purple. Images come from the actual CAD/mesh.

The ports terminate uniform microstrip feeds. A 5 mm face spans about **13.5 trace widths**, and the feeds are **6 mm apart**; the face edges remain separated by 1 mm. The ground-to-roof port height is **2.7104 mm**. Width and feed length are checked below rather than accepted from a dimensional rule alone.

The box has PEC exterior walls except at the ports. No SMA connectors, solder mask, copper roughness or coupon access lines are included. L3 and Bottom are screened by intact L2. Reported loss includes the explicit modelled feeds, so changing their length also changes physical attenuation and phase.

## 4. Port validation and solver

The current formulation is EMerge 3.0.10 **WavePort(number_of_modes=1)**. It uses the modal termination and power projection for the inhomogeneous microstrip cross-section. It is not the earlier local **ModalPort(modetype='TEM')** approximation. The spatial port faces are the same kind of plane in both cases; the boundary operator differs.

![Lossless power-conservation controls](../assets/half_wave/power_audit.png)

On the **same uniform-line mesh**, the legacy setup gives **0.94158** for Σ|Si1|², while WavePort gives **1.0000000000**. On the full lossless four-port coupler, the maximum power-sum error across the four excitations is **2.1e-11**; on the line it is **7.9e-12**. These checks use PEC, zero tanδ, and **no S-entry/column caps or imposed reciprocity**.

This resolves the lossless power-balance problem for the current model. The original-comb rerun below uses the same WavePort formulation and its own lossless control. These checks distinguish model revisions from unverified fabrication effects; they do not by themselves identify the cause of the measured discrepancy.

The solve uses **second-order field elements**, **CORVID 0.5.3**, relative residual target **10⁻⁹**, 8 CPU threads and one assembled frequency at a time. Eleven frequencies are directly solved from 5.725 to 5.875 GHz; lines join the samples. No fitted frequency sweep is used. The recorded nominal sweep takes **222.1 s**, with **17.3 GB** peak working set.

![Algebraic solver check on the same line-control mesh](../assets/half_wave/solver_check.png)

SPARTA 0.3.9 and CORVID agree within **1.4e-12** in the complex two-port S-matrix at 5.8 GHz. This checks the algebraic solvers on the smaller line control, not an independent EM formulation. [EMerge](https://pypi.org/project/emerge/3.0.10/) · [CORVID](https://pypi.org/project/corvid-solver/0.5.3/).

## 5. Predicted coupler response

![Current four S-parameters](../assets/half_wave/final_sparameters.png)

| Quantity | At 5.8 GHz | Across 5.725–5.875 GHz |
|---|---:|---:|
| S11, input reflection | -34.32 dB | -36.20…-32.78 dB |
| S21, through | -0.64 dB | -0.64…-0.63 dB |
| S31, near-end isolation | -56.05 dB | -64.03…-50.19 dB |
| S41, far-end forward coupling | -22.33 dB | -22.46…-22.20 dB |
| Forward directivity | 33.73 dB | 28.00…41.57 dB |

![Forward and reverse sampling](../assets/half_wave/bidirectional.png)

Excitation at P1 couples to P4; excitation at P2 couples to P3. The four-port solve checks both directions. All unused ports are matched to 50 Ω.

![Actual electric field at 5.8 GHz](../assets/half_wave/wide_wave_p5p0_fields.png)

The field slice is halfway through the dielectric, with P1 excited. The magnitude shows the weak wave developing towards P4; the real vertical field shows one RF phase.

![RF phase animation of the actual FEM field](../assets/half_wave/rf_phase.gif)

The animation evaluates Re(Ez·exp(jφ)) from the saved complex field. A colour zero is an instantaneous field zero, not a power null.

## 6. Port size, distance and mesh checks

![Port-width comparison](../assets/half_wave/port_width_check.png)

Changing only the port width from **3.7 to 5.0 mm**, with the same reference-plane locations, changes directivity by at most **1.27 dB** and coupling by **0.020 dB** at the three common frequencies. Increasing it again to **5.8 mm** changes D by at most **0.42 dB**, with sampled minimum D **28.19 dB**, versus **28.00 dB** at 5 mm. This is a width check of the WavePort model, not a comparison with the superseded narrow-feed geometry.

![Reference planes farther from the fanouts](../assets/half_wave/feed_length_check.png)

Extending each uniform feed from **3.0 to 4.5 mm** changes raw directivity by up to **7.54 dB**. This changes a physical line whose impedance is not exactly 50 Ω, so it also transforms the load seen by the coupler. We explicitly simulate the added **1.5 mm uniform line**, then remove its loss, phase and mismatch from all four ports. At the original reference planes, the maximum difference in D is **0.75 dB** at the three common samples. The numerical inverse is checked by cascading the removed line back on and recovering the original result.

![Actual surface mesh](../assets/half_wave/mesh.png)

![Actual mesh near a fanout](../assets/half_wave/mesh_detail.png)

| Mesh target | Nominal | Trace-edge refinement |
|---|---:|---:|
| Trace surfaces | 0.20 mm | 0.16 mm |
| Trace edges | 0.070 mm | 0.050 mm |
| Port faces | 0.32 mm | 0.32 mm |
| Substrate domain | 0.65 mm | 0.65 mm |
| Tetrahedra | 261,921 | 392,453 |
| Field order | 2 | 2 |

![Trace-edge refinement check](../assets/half_wave/mesh_refinement.png)

The edge refinement changes directivity by at most **4.20 dB** at 5.725/5.800/5.875 GHz, and the sampled minimum changes from **28.00 to 30.00 dB**. The deepest isolation dip remains mesh-sensitive; the 40 dB-level peak should not be read as a precise hardware prediction. Coupling changes by only **0.034 dB**. Separately, refining the port-face target from **0.32 to 0.28 mm** changes D by **0.15 dB** and coupling by **0.001 dB** at 5.8 GHz. These are targeted checks; a three-point or one-point control is not presented as an eleven-point sweep.

The larger WavePort faces produce dense boundary terms. A 0.16 mm port-face attempt exhausted available RAM and was stopped without a result. The current port mesh keeps the conductor-edge refinement while limiting the larger face's distant mesh; its size targets and convergence checks are explicit above.

## 7. Sensitivity around εr = 4.8

![Full-FEM material sensitivity around the current nominal case](../assets/half_wave/fem_material.png)

These are **the same geometry, ports and loss assumptions**, with bulk εr = **4.7 / 4.8 / 4.9**. The nominal curve has eleven direct samples; the two perturbed cases have the two edges and centre. Their sampled minimum directivities are **31.88 / 28.00 / 24.23 dB**. Length is held fixed; the perturbed cases are not individually retuned.

![Input reflection on a zoomed 50 Ω Smith chart](../assets/half_wave/smith_chart.png)

This sensitivity plot describes the actual FEM candidate. The uniform analytical model above explains the mechanism and supplies a starting length; it is not substituted for the final model's tolerance response.

## 8. Original comb rerun: fixed copper, updated model

The original **R058 / final51** copper polygons are imported directly from their saved layout, rather than redrawn: **L = 5.10 mm, width = 0.37 mm, coupled gap = 0.13 mm, three 0.10 mm fingers per side/end and 0.48 mm overlap**. The original 45° fanouts, 1.5 mm feeds, intact L2 and **13.113 × 6.870 mm** board/box footprint are retained. The outline SHA-256 is `29987d7e11ba7f312522bda83afacfa76c1a6ad3223d43f301767bf31fea59cb`.

![Original copper used for the rerun](../assets/half_wave/comb_layout.png)

This rerun uses **εr = 4.8, tanδ = 0.020, finite copper and WavePorts**, with eleven directly solved frequencies over **5.725–5.875 GHz**. The unchanged feeds are only 2.5 mm apart, so the original 1.85 mm port faces are used and checked against 2.30 mm faces; 5 mm faces would overlap. The original core is not given the half-wave design's new fanouts.

**For the comb, P3 is coupled and P4 isolated:** D = S31(dB) − S41(dB). For the half-wave candidate those roles are reversed. All comparisons below use the correct role for each geometry.

![Updated original-comb S-parameters](../assets/half_wave/comb_updated_sparameters.png)

| Original comb | Coupling at 5.8 GHz | Isolation at 5.8 GHz | D at 5.8 GHz | Sampled minimum D, 150 MHz |
|---|---:|---:|---:|---:|
| Historical εr = 4.4, legacy ports | -15.29 dB | -47.71 dB | 32.42 dB | 30.95 dB |
| Current WavePorts, εr = 4.4 | -15.10 dB | -47.23 dB | 32.13 dB | 30.70 dB (3 points) |
| Current WavePorts, εr = 4.8 | -15.44 dB | -40.88 dB | 25.44 dB | 25.02 dB (11 points) |

![Original comb: historical and current material models](../assets/half_wave/comb_model_update.png)

The two current cases hold geometry, port formulation and mesh rules fixed, so their difference tests Dk. The historical comparison also changes EMerge version and meshing, and should not be attributed to the port operator alone.

![Port-width and trace-edge checks on the original comb](../assets/half_wave/comb_checks.png)

The wider-port control gives **24.54 dB** sampled minimum D; the 30 µm-edge refinement gives **23.66 dB**, versus **25.02 dB** nominal. The nominal mesh has **271,995 tetrahedra**, and the refined mesh **375,016**. The original-comb PEC/zero-loss control has maximum power-sum error **2.9e-12**, with S corrections disabled.

At 5.8 GHz the edge refinement lowers D by **1.49 dB**. Treat the nominal 25 dB result as approximate; the deepest isolation is more mesh-sensitive than coupling. These checks do not establish sub-dB directivity convergence.

![Original comb, half-wave candidate and representative measurements](../assets/half_wave/comb_vs_halfwave.png)

**Verdict:** The prediction changes from **32.42 to 25.44 dB at 5.8 GHz**. The representative horizontal a/c recording gives **18.46 dB apparent D**, and vertical a/c **11.10 dB**. The updated model narrows the discrepancy but still does **not** explain the full measured deficit. It does not establish that the combs had no effect, or prove that weaving caused the remaining error. Load/launch reflections, as-built geometry and local dielectric variation remain separate hypotheses.

The dashed measurement curves are **apparent** directivity at connector planes, with different terminations and, for horizontal/vertical coupons, different sessions. They are representative recordings, not an independently de-embedded intrinsic result. The two horizontal ratios reuse the original S31 trace. The [measurement comparison](Coupler%20Measurement%20Comparison.md) retains the full load/reconnection analysis. The FEM curves exclude SMA connectors and long coupon access lines; ordinary equal matched feed loss would largely cancel in D, whereas feed/load reflections would not.

This compares an **unchanged, as-built comb layout** with the proposed half-wave candidate. It does not compare the best possible comb design retuned for εr = 4.8. [Updated original-comb four-port Touchstone](../assets/half_wave/comb_er4p8_wave_50ohm.s4p).

### Connector and load mismatch

![Loaded isolation and launch-mismatch sensitivity](../assets/half_wave/comb_loaded_isolation.png)

The black curves use the **new comb FEM**, the measured complex load reflections, and the same empirical feed loss/phase budget as the [coupon analysis](Coupler%20Measurement%20Comparison.md): the 10 mm transmission plus 36.85 mm extra route, with propagation extracted from 90/10 mm. With matched launches, the predicted S41 at 5.8 GHz is **-38.10 dB (a/b)** and **-42.77 dB (a/c)**. Load a was the calibration standard: these calculations assume it is ideal.

The coloured bands add **nonideal connector/launch matching**. Each of four interfaces is passive and reciprocal, with return loss 10, 15, 20 or 25 dB. For each level, 512 fixed-seed combinations of independent interface phases are evaluated, including all repeated reflections. These are sensitivity cases, **not extracted connector parameters or confidence intervals**. No phase is fitted to the coupler measurements. Return loss refers to one model interface, not the measured return loss of a two-launch coupon.

For interface reflection $r=\rho e^{j\phi}$, the lossless mismatch and following matched feed $u$ give

$$
E=\begin{bmatrix}r & \sqrt{1-\rho^2}u\\ \sqrt{1-\rho^2}u & -r^*u^2\end{bmatrix},\qquad \rho=10^{-RL/20}.
$$

The feed budget already contains measured launch insertion loss; adding this interface is an extra mismatch sensitivity, not a unique decomposition of that measurement. The connector-inclusive coupon FEM contains both launches together; neither it nor the incomplete measured reverse parameters uniquely determines four individual launch networks.

![Directivity sensitivity with the measured a/c load arrangement](../assets/half_wave/comb_loaded_directivity.png)

Here coupling is calculated with P2=a/P4=c and isolation with P2=a/P3=c, matching the recording arrangements. For each assembled four-port $S$, unused ports $B$ are terminated through

$$
\widetilde S_{k1}=S_{k1}+S_{kB}\Gamma_B(I-S_{BB}\Gamma_B)^{-1}S_{B1}.
$$

At 5.8 GHz, **20 dB interface return loss** gives an a/c apparent-D phase-sample median of **19.6 dB**, with some cases as low as **13.8 dB**. Each interface reflects only 1% of incident power. Deep improvements at other phases are cancellation, not a robust design gain; the plot concentrates on the median and degraded cases.

**Launch reflections can spoil or improve the cancellation; ordinary matched loss cannot do that.** The plots quantify that sensitivity without claiming to identify the actual connector errors. VNA source/receiver mismatch remains excluded. [Model values and source hashes](../assets/half_wave/comb_loading_metrics.json).



## 9. Verdict and reproducibility

The plain half-wave geometry remains a candidate for forward/reflected power monitoring, with weaker coupling and no small comb features. The original-comb comparison uses the updated material model and WavePorts. Its separate network calculation includes measured loads, empirical feed loss/phase and passive launch-mismatch sensitivity. That sensitivity can produce substantial degradation, but does not identify the actual launch errors. The FEM curves themselves describe 50 Ω-terminated cores in the stated PEC boxes; the whole measured coupon has not been solved as one geometry.

[Current four-port Touchstone](../assets/half_wave/half_wave_current_50ohm.s4p) · [Current run catalogue](../assets/half_wave/run_catalogue.csv) · [Raw metrics and provenance](../assets/half_wave/metrics.json) · [Study inputs](../assets/half_wave/current_study.json) · [Code and Windows commands](../../../../../Frontend/emerge/half_wave/README.md).

Geometry is in `geometry.py`, mesh/ports/solver in `run.py`, sequential checks in `validate.py`, saved-data handling in `data.py`, figures in `plots.py`, and this page in `report.py`. Old trials retain their own raw matrices, metadata and source snapshots; they are not mixed into the current nominal curves.
