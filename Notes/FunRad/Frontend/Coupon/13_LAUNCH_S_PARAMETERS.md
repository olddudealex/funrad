# Launch S-parameters: measured versus EMerge

**One launch reflects about 20% of the wave amplitude at 5.8 GHz (−14 to −15 dB), in both measurement and EMerge.** Size and phase now agree: seen from the track, the phase is 28° measured and 20° simulated.

| One launch at 5.8 GHz | Measured | Spread over line choices | EMerge |
|---|---:|---:|---:|
| S11, seen from the cable | −17.4 dB | −19.3 … −15.5 | −13.9 dB |
| **S22 = $e_{11}$, seen from the track** | **−14.7 dB** | −17.0 … −13.3 | **−13.8 dB** |
| S22 phase | 28° | 18 … 37° | 20° |
| S21, one pass | −0.09 dB | −0.25 … −0.01 | −0.28 dB |

**What changed on 2026-12-22:** the measured phase used to differ by 47°. The cause was the reference plane of S21 in the VNA files, not the launch. It is now corrected; see [Reference planes](#reference-planes).

**For the next coupon:** in simulation, a closer top ground together with a longer L2 opening reduces the launch reflection from −14 to −25 dB. See [A better launch](#a-better-launch-for-the-next-coupon). It is not measured yet.

## What "one launch" means

![One launch: hardware, reference planes and S-parameters](assets/launch/launch_planes.png)

The launch is everything between the cable and the plain track: SMA connector, solder joint, pad and taper. It is described as a block with two sides:

- **S11** is the reflection seen from the cable.
- **S22** is the reflection seen from the track. The coupler report calls it $e_{11}$.
- **S21** is the transmission through the launch.

The track side is referenced to the **pad centre** and to the track's own impedance, not exactly 50 Ω. The revision B launch is used: 2.8 × 4.8 mm opening in L2.

## Reference planes

A reference plane is the point where a phase is counted from. **EMerge and the VNA files use different planes**, so they must be brought together before phases are compared.

![Reference planes in EMerge and in the VNA files](assets/launch/reference_planes.png)

| Plane | Where it is | How we know |
|---|---|---|
| Track side, both | pad centre | defined by the known line lengths: 14.8, 44.8 and 94.8 mm |
| EMerge port | inside the barrel, 8.1 mm from the board edge | set in the model |
| VNA, S11 | **46.5 ps inside the EMerge port**, about at the start of the pad | phase of S11 against EMerge |
| VNA, S21 | **23.5 ps longer than the S11 plane allows** | energy conservation, measurement only |

**Data used:** the 10, 40 and 90 mm line coupons from the December session, each measured in both directions. Each has S11 and S21 with the VNA connected, and S11 with load A at the far end. The coupler files were not used. No file of the calibration through exists.

### Phase before and after the correction

![Phase of S11, S22 and S21 before and after the correction](assets/launch/phase_before_after.png)

Top: every phase counted from its own plane. Bottom: 23.5 ps removed from the measured S21, and EMerge moved to the VNA plane.

| Difference between measurement and EMerge, 5.3–6.3 GHz | Before: typical | After: typical | After: largest |
|---|---:|---:|---:|
| S11 | 164° | 5° | 10° |
| S22 | 47° | 11° | 21° |
| S21 | 106° | 1° | 4° |

**S22 is the strongest check,** because its correction comes from the measurement alone. The S11 plane was chosen to fit EMerge, so there only the slope is a check. The sign of S21 is also chosen to match, because the lines give only $S_{21}^2$.

### How the S21 offset was found

A launch with little loss must conserve energy: the power coming out equals the power going in. Send a wave $a_1$ from the cable and $a_2$ from the track. The outgoing waves are

$$
b_1=S_{11}a_1+S_{21}a_2,\qquad b_2=S_{21}a_1+S_{22}a_2,\qquad
|b_1|^2+|b_2|^2=|a_1|^2+|a_2|^2 .
$$

Insert $b_1$ and $b_2$ into the power equation. The right side has no term that mixes $a_1$ and $a_2$, so the mixed terms on the left must cancel:

$$
S_{11}^*S_{21}+S_{21}^*S_{22}=0 .
$$

The two terms are equal in size and opposite in sign, so their phases differ by 180°. This ties the three phases together:

$$
\angle S_{11}+\angle S_{22}-2\angle S_{21}=180^\circ .
$$

Moving the S11 plane does not break this rule, because it changes $\angle S_{11}$ and $2\angle S_{21}$ equally. EMerge obeys it within 3°. **The measured launch missed it by about 100°**, so S11 and S21 in the files cannot share one plane.

Suppose every S21 file has an extra delay $\delta$, with $\omega=2\pi f$. The launch fit then hides it in two numbers:

$$
S_{21}^2\rightarrow S_{21}^2e^{-j\omega\delta},\qquad
S_{22}\rightarrow S_{22}e^{+j\omega\delta}.
$$

The product of the two, which sets the reflections in S11, does not change, so the fit still looks good. But the rule above is now wrong by $2\omega\delta$. The measured error gives $\delta=23$ ps, with 18–29 ps over most of the band. We use **23.5 ps**, which turns S22 by **49°** at 5.8 GHz. The old difference to EMerge was 47°.

This used no simulation, except to exclude the second solution, in which S22 would point the opposite way.

### How the S11 plane was found

Moving a plane by a time $\tau$ turns S11 by $2\omega\tau$, because the wave passes the distance twice. At 5.8 GHz this repeats every 86 ps, so two positions fit: 46.5 ps inside the EMerge port, or 39.5 ps outside. The slope over frequency decides between them:

![Measured minus EMerge phase, with the slopes expected for both plane positions](assets/launch/plane_slopes.png)

Vertical axis: measured phase minus EMerge phase, each from its own plane. A plane inside the port makes the difference rise with frequency, and a plane outside makes it fall. The S21 files are shown after the 23.5 ps correction. A line has a launch at each end, so its S21 turns by the same $2\omega\tau$.

**All six S21 files rise.** Straight-line fits give 46 to 51 ps inside. S11 rises too, but less steadily. The waves on top of the slope are the same in all files, so they most likely come from the VNA or the cables.

### Why the planes are so deep

The calibration defines the VNA planes. The VNA places the S11 plane where it assumes the **open and short** reflect. If they are a length away from the connector but the VNA counts that length as zero, the plane moves into the board by the same length. The **through** sets the S21 reference in the same way.

| Calibration part | Length needed, from the connector end |
|---|---:|
| Open and short | about 54 ps (11 mm of PTFE) |
| Through | about 84 ps (17 mm of PTFE) |

This is the **likely cause, but not proven**: the lengths of the parts were not measured.

**A long load does not move the plane.** The VNA assumes that the load reflects nothing. If that is true, its length does not matter. If it reflects a little, it adds a small error to S11. Calculated for this launch, with any load length up to 400 ps:

| Reflection of the calibration load | Largest phase error in S11 |
|---:|---:|
| −40 dB | 3° |
| −30 dB | 10° |
| −20 dB | 34° |

The difference to explain is about 160°. **The load could explain something else:** the S11 size, which is 3–4 dB lower than in EMerge. A calibration load reflecting about −23 dB would be enough. This is not proven either.

## Comparison

![S11, S22 and S21 of one launch](assets/launch/launch_comparison.png)

Size only; the phases are [above](#phase-before-and-after-the-correction). Blue band: the result for each choice of line coupons. It shows sensitivity to the choice; it is not a statistical error bar. Grey: 5.725–5.875 GHz.

![S22 on a Smith chart](assets/launch/launch_smith.png)

| Measured / EMerge | 5.725 GHz | 5.8 GHz | 5.875 GHz |
|---|---:|---:|---:|
| S11, dB | −17.8 / −14.0 | −17.4 / −13.9 | −17.8 / −13.9 |
| S22, dB | −15.7 / −14.0 | −14.7 / −13.8 | −14.4 / −13.7 |
| S22, phase | 33° / 20° | 28° / 20° | 20° / 21° |
| S21, dB | −0.39 / −0.26 | −0.09 / −0.28 | −0.45 / −0.32 |

- **S22 agrees in size and phase.** In the operating band the phase differs by 13° or less, within the spread between line choices.
- **S11 is still 3–4 dB lower in the measurement.** For a launch with little loss, S11 and S22 should be almost equal, as they are in EMerge. The S21 correction does not explain this. A calibration load with about −23 dB reflection could, see [above](#why-the-planes-are-so-deep).
- **S21 cannot rise above 0 dB.** The measured ripple of about ±0.3 dB is therefore an error, not a property of the launch.

**Why this matters:** with the corrected launch, the directivity of the coupler itself rises from about 10 dB to 14–17 dB. See [the coupler report](../Coupler/Coupler%20Connector%20De-embedding.md#34-the-s21-reference-plane).

## How the numbers were obtained

**Measurement.** The 10, 40 and 90 mm lines from the December session are fitted with one shared launch. The [coupler report](../Coupler/Coupler%20Connector%20De-embedding.md#2-from-travelling-waves-to-the-model) derives the equations.

**EMerge.** The same idea is used: two coupons that differ only in track length, here 10 and 17 mm, give the launch and the track. The connector model is the one from [report 04](04_COAX_RESULTS.md), with εr = 4.8.

**Check of the method.** The launch found from these two coupons predicts a third EMerge coupon (13.5 mm) that was not used. The largest error is 0.005 in S11 and 0.003 in S21, against a launch reflection of 0.20.

### Added ground vias

The simulated pair has extra ground vias beside the track. **The real boards do not have them.** Without them, the 17 mm model loses about 10% more power near 5.8 GHz, and the two coupons no longer share the same launch:

![Power lost in the simulated coupons with and without added vias](assets/launch/plane_resonance.png)

Because vias between the ground planes remove the peak, it is most likely a resonance between those planes. The measured 10, 40 and 90 mm boards also have no vias along the track. If they resonate too, each one has a slightly different launch, and the fit is affected. This is a possible cause of the remaining differences, **not a proven one**: the measured ripple occurs at the same frequencies on all three lengths, which points to the VNA or cables instead.

## Line measurements, December session

| Line | S21 at 5.8 GHz, direct / reverse, dB | Terminated S11 at 5.8 GHz, direct / reverse, dB |
|---|---:|---:|
| 10 mm horizontal | −0.51 / −0.50 | −21.1 / −22.5 |
| 40 mm horizontal | −1.69 / −1.67 | −18.0\* / −19.2 |
| 90 mm horizontal | −3.60 / −3.68 | −16.7 / −15.2 |
| 90 mm vertical | −3.72 / −3.77 | −15.7 / −14.2 |

\* This file disagrees with all the others, most likely because of a connection error. It is not used in the launch fit.

| Track at 5.8 GHz | Measured (launch fit) | EMerge, εr = 4.8 |
|---|---:|---:|
| $\varepsilon_\mathrm{eff}$ | 3.46 | 3.58 |
| Loss, dB/cm | 0.36 | 0.24 |

**Corrected on 2026-12-25:** 3.58 is about 2.5% too high. The coupon model uses first-order elements, which are not accurate enough for the delay. A plain track with second-order elements gives **3.48** at εr = 4.8, close to the measurement. How much this changes the simulated launch was not checked.

The real track has more loss than the model. Rough copper and nickel can explain part of it; see [report 14](14_ROUGHNESS_AND_NICKEL.md). A different track impedance would also change $e_{11}$, so part of the remaining difference may come from there.

## A better launch for the next coupon

**Two layout changes together reduce the simulated reflection of one launch from −13.9 to −24.8 dB at 5.8 GHz.** The connector stays the same. Neither change is enough alone.

**This is a simulation result only.** For today's launch, EMerge and the corrected measurement still differ by 0.033 in S22. If the new launch has an error of the same size, it would measure **−21 dB in the worst case**. Build it next to today's launch and compare them.

### Geometry

![Today's and the improved launch, top view and cut](assets/launch/improved_geometry.png)

| Dimension | Today (revision B) | Improved |
|---|---:|---:|
| Pad edge to top ground | 1.35 mm | **0.5 mm** |
| Top ground, from the board edge | 0.28–5.08 mm | **0.28–6.27 mm** (end of the taper) |
| L2 opening, width × length from the pad start | 2.8 × 4.8 mm | **2.8 × 5.6 mm** |
| Added ground vias, each side | none | **7, drill 0.3 mm** |
| Added vias: distance from the track centre | – | **1.75 mm** |
| Added vias: position from the board edge | – | **0.68–5.88 mm, every 0.87 mm** |
| Pad, taper, L3 and bottom ground | – | unchanged |

The L2 opening starts at the board edge, as today: there is no L2 copper between the edge and the pad.

![Simulated model: improved launch](assets/launch/improved_model.png)

Purple: the wider top ground. The small vias beside the track are only in the model, see [Added ground vias](#added-ground-vias).

### S-parameters

![S-parameters of today's launch and three variants](assets/launch/improved_s_parameters.png)

One launch at 5.8 GHz, εr = 4.8. The range is over 5.4–6.2 GHz:

| Pad to ground | L2 opening | S22 = $e_{11}$ | S22 range | S22 phase | S11 | S21 |
|---:|---:|---:|---:|---:|---:|---:|
| 1.35 mm (today) | 2.8 × 4.8 mm | −13.9 dB | −14.7 … −13.2 | 20° | −14.0 dB | −0.27 dB |
| 0.5 mm | 2.8 × 4.8 mm | −14.8 dB | −15.5 … −14.2 | −5° | −15.0 dB | −0.21 dB |
| 1.35 mm | 2.8 × 5.6 mm | −16.1 dB | −16.8 … −16.1 | 95° | −16.6 dB | −0.15 dB |
| **0.5 mm** | **2.8 × 5.6 mm** | **−24.8 dB** | **−25.7 … −24.5** | 93° | **−24.4 dB** | **−0.08 dB** |

**Why both are needed.** On the Smith chart, the two changes move the reflection in different directions. The closer ground adds capacitance, and the longer opening adds inductance. Only together do they bring it close to the centre.

**What it means for the coupler.** Take the simulated comb coupler (22 dB directivity by itself) with perfect loads, and add this launch at all four ports. In the worst case of reflection phase, the board would show:

| Launch | Lowest directivity at 5.8 GHz |
|---|---:|
| Today | 8.5 dB |
| Improved | 15.5 dB |

So even this launch does not show the full 22 dB for certain. Terminating resistors on the board are still needed.

### Checks

| Check | Result |
|---|---|
| Predict a 13.5 mm coupon that was not used | largest error 0.002 in S11, 0.003 in S21 |
| Half model against the full model (today's launch, 10 mm coupon) | largest difference 0.002 in S11, 0.009 in S21 |
| Finer mesh, 28% more elements | S22 −24.5 dB instead of −24.8 dB |
| L2 opening 5.4 mm instead of 5.6 mm | S22 −23.8 dB |
| εr = 4.5 instead of 4.8 | S22 −23.2 dB |

Between 5.4 and 5.6 mm, the opening length changes the result by only 1 dB. At 4.8 mm it is 10 dB worse. An opening of 5.2 mm could not be meshed, so there is no result between 4.8 and 5.4 mm.

### Mesh and solver

The model is symmetric, so only half of it is solved. The cut plane is a magnetic wall.

![Mesh from above: pad, taper, track and top ground](assets/launch/improved_mesh_top.png)

Mesh seen from above, one half. Yellow: signal and vias. Purple: new top ground.

![Mesh in the cut plane through the pin](assets/launch/improved_mesh_cut.png)

Mesh in the cut plane. Brown: metal, green: FR4, cream: PTFE, white: air.

| Improved launch, 10 mm coupon, half model | Mesh used | Finer check |
|---|---:|---:|
| Target size at the edges of pad and track | 0.045 mm | 0.035 mm |
| Target size on pad and track surfaces | 0.15 mm | 0.12 mm |
| Target size at the coax ports | 0.18 mm | 0.15 mm |
| Target size on the connector | 0.375 mm | 0.3 mm |
| Target size in the FR4 | 0.75 mm | 0.6 mm |
| Tetrahedra | 326,804 | 418,861 |
| Nodes | 57,269 | 72,904 |
| Solve time, five frequencies | 40 s | 56 s |

| Setting | Value |
|---|---|
| Solver | EMerge 2.8.9, first-order elements |
| Frequencies | 5.4, 5.6, 5.8, 6.0 and 6.2 GHz |
| FR4 | εr 4.8, loss tangent 0.02 |
| Copper | 5.8 × 10⁷ S/m, no solder mask |
| Ports | coax ports inside both connectors |
| Outer boundary | absorbing, first order |

### Before using it in a layout

- **Build both launches on the same coupon,** each with two track lengths. Only this shows whether the improvement is real.
- **Keep solder mask between the pad and the new ground.** The gap is only 0.5 mm, so solder could bridge it. The mask is not in the model.
- **Check the 0.3 mm vias against the L2 opening.** Their holes are 0.2 mm from its edge.

## Limits

- The December lines cover only 5.3–6.3 GHz.
- All launches are assumed identical. Solder joints vary.
- EMerge uses a simplified connector, and one value of εr.
- The S21 offset is a constant delay taken from the data. Its cause was not checked on the VNA.

**To confirm the phase,** add a short or an open at the pad centre on the next coupon. It gives the phase of $e_{11}$ without relying on line lengths.

## Data and reproduction

Numbers: [metrics.json](assets/launch/metrics.json) (launch, track, checks, file hashes) and [improved_metrics.json](assets/launch/improved_metrics.json) (better launch and its mesh). Raw files: [December session](measurements/2026-12-13-remeasurements/). From `Frontend/emerge`:

```powershell
python -m coupon_10mm.report_launch   # figures and numbers, no EM solve
python -m coupon_10mm.report_launch_ground --mesh-views   # better launch: figures and numbers, no EM solve
python -m unittest tests.test_coupler_core
```

The EMerge coupons are solved with `coupon_10mm.connector_model` and the options `--l2-opening 2.8 4.8 --frequency-grid flatness --mesh-profile refined --pcb-er 4.8 --stitched --solve`, plus `--extra-length 0`, `3.5` or `7`.

The better launch uses `--l2-opening 2.8 5.6 --launch-ground 0.5 --half --frequency-grid launch --mesh-profile refined --pcb-er 4.8 --stitched`: once with `--mesh`, then with `--reuse-mesh --solve`.
