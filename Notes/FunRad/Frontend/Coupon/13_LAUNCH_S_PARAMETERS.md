# Launch S-parameters: measured versus EMerge

**One launch reflects about 20% of the wave amplitude at 5.8 GHz (−14 to −15 dB), in both measurement and EMerge.** Size and phase now agree: seen from the track, the phase is 28° measured and 20° simulated.

| One launch at 5.8 GHz | Measured | Spread over line choices | EMerge |
|---|---:|---:|---:|
| S11, seen from the cable | −17.4 dB | −19.3 … −15.5 | −13.9 dB |
| **S22 = $e_{11}$, seen from the track** | **−14.7 dB** | −17.0 … −13.3 | **−13.8 dB** |
| S22 phase | 28° | 18 … 37° | 20° |
| S21, one pass | −0.09 dB | −0.25 … −0.01 | −0.28 dB |

**What changed on 2026-12-22:** the measured phase used to differ by 47°. The cause was the reference plane of S21 in the VNA files, not the launch. It is now corrected; see [Reference planes](#reference-planes).

**For the next coupon:** in simulation, a new ground layout around the pad reduces the launch reflection from −14 to below −40 dB. See [A better launch](#a-better-launch-for-the-next-coupon). It is not measured yet; expect about −29 to −34 dB on a real board.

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

**The new launch reflects −48 dB at 5.8 GHz in simulation, and at most −40 dB from 5.4 to 6.2 GHz.** Today's launch reflects −14 dB in the same simulation. The connector, the pad and the taper stay the same; only the ground around them changes.

This is a **simulation result only**. With the errors we know, expect **about −29 to −34 dB** on a real board, see [How far to trust it](#how-far-to-trust-it).

### Geometry

![Today's and the new launch, top view and cut](assets/launch/improved_geometry.png)

| Dimension | Today (revision B) | New |
|---|---:|---:|
| L2 opening, width × length from the pad start | 2.8 × 4.8 mm | **2.0 × 5.65 mm** |
| Pad edge to top ground | 1.35 mm | **0.5 mm** |
| Top ground, from the board edge | 0.28–5.08 mm | **0.28–6.27 mm** (end of the taper) |
| Added ground vias, each side | none | **7, drill 0.3 mm** |
| Added vias: distance from the track centre | – | **1.45 mm** |
| Added vias: position from the board edge | – | **0.68–5.88 mm, every 0.87 mm** |
| Pad, taper, L3 and bottom ground | – | unchanged |

The L2 opening starts at the board edge, as today: there is no L2 copper between the edge and the pad.

![Simulated model: new launch](assets/launch/improved_model.png)

Purple: the wider top ground. The small vias beside the track are only in the model, see [Added ground vias](#added-ground-vias).

### How the opening was found

With the top ground at 0.5 mm, the width and the length of the L2 opening were changed one after the other. The width has the strongest effect:

![Reflection for each width of the L2 opening](assets/launch/launch_width.png)

*Smooth copper, opening 5.6 mm long. A wider opening adds inductance, a narrower one adds capacitance. At 2.0 mm they nearly cancel.*

| L2 opening, smooth copper | S22 at 5.8 GHz, εr 4.5 | S22 at 5.8 GHz, εr 4.8 |
|---|---:|---:|
| 2.8 × 5.6 mm | −23.2 dB | −24.8 dB |
| 2.2 × 5.6 mm | −29.8 dB | −32.9 dB |
| 2.0 × 5.6 mm | −38.7 dB | −33.2 dB |
| 1.8 × 5.6 mm | −24.3 dB | −22.5 dB |
| **2.0 × 5.65 mm** | **−48.0 dB** | **−37.0 dB** |
| 2.0 × 5.7 mm | −41.8 dB | −39.1 dB |

### S-parameters

With rough copper and nickel from [report 14](14_ROUGHNESS_AND_NICKEL.md), εr = 4.5:

![S-parameters of today's and the new launch](assets/launch/improved_s_parameters.png)

| One launch | S22 = $e_{11}$, 5.8 GHz | S22, worst 5.4–6.2 GHz | S11, 5.8 GHz | S21, 5.8 GHz |
|---|---:|---:|---:|---:|
| Today | −14.3 dB | −13.5 dB | −14.4 dB | −0.23 dB |
| **New** | **−48.4 dB** | **−40.2 dB** | **−48.3 dB** | **−0.05 dB** |

**What it means for the coupler.** Take the simulated comb coupler (22 dB directivity by itself) with perfect loads, and add this launch at all four ports. In the worst case of reflection phase, the board would show **21.4 dB** with the new launch, against 8.9 dB with today's.

### How far to trust it

One change at a time, rough copper and nickel, εr = 4.5:

| Change | S22 at 5.8 GHz | S22, worst 5.4–6.2 GHz |
|---|---:|---:|
| As designed | −48.4 dB | −40.2 dB |
| Finer mesh, 29% more elements | −53.1 dB | −41.7 dB |
| Connector 0.15 mm sideways | −42.4 dB | −37.7 dB |
| Copper 25 µm narrower everywhere | −38.8 dB | −38.0 dB |
| **Connector 0.2 mm further from the board edge** | **−34.5 dB** | **−33.5 dB** |

- **Below about −40 dB the exact number means nothing.** Small changes move it by several dB. What matters is that every case stays below −33 dB.
- **Press the connector against the board edge when soldering.** The model has a 0.1 mm gap there. This tolerance matters most.
- **The simulation fits today's launch better with rough copper and nickel:** −14.3 dB at 24°, against −14.7 dB at 28° measured. The difference is 0.016 in S22, half of the 0.033 with smooth copper and εr = 4.8.
- **If the new launch has the same error,** it would measure −34 dB in the worst case, or −29 dB with the larger smooth-copper difference.
- **A third coupon length agrees.** A 13.5 mm coupon that was not used is predicted within 0.002.

### Mesh and solver

The model is symmetric, so only half of it is solved; only the sideways connector needs the full model. The cut plane is a magnetic wall. For today's launch, half and full model differ by at most 0.002 in S11 and 0.009 in S21.

![Mesh from above: pad, taper, track and top ground](assets/launch/improved_mesh_top.png)

Mesh seen from above, one half. Yellow: signal and vias. Purple: new top ground.

![Mesh in the cut plane through the pin](assets/launch/improved_mesh_cut.png)

Mesh in the cut plane. Brown: metal, green: FR4, cream: PTFE, white: air.

| New launch, 10 mm coupon, half model | Mesh used | Finer check |
|---|---:|---:|
| Target size at the edges of pad and track | 0.045 mm | 0.035 mm |
| Target size on pad and track surfaces | 0.15 mm | 0.12 mm |
| Target size at the coax ports | 0.18 mm | 0.15 mm |
| Target size on the connector | 0.375 mm | 0.3 mm |
| Target size in the FR4 | 0.75 mm | 0.6 mm |
| Tetrahedra | 326,115 | 419,396 |
| Nodes | 57,180 | 73,002 |
| Solve time, five frequencies | 39 s | 55 s |

| Setting | Value |
|---|---|
| Solver | EMerge 2.8.9, first-order elements |
| Frequencies | 5.4, 5.6, 5.8, 6.0 and 6.2 GHz |
| FR4 | εr 4.5, loss tangent 0.02 |
| Board copper | rough: Rq 2.8 µm where the foil meets the FR4, 0.6 µm on top of L2; nickel on the outside of the top copper |
| Vias, connector | smooth, 5.8 × 10⁷ S/m |
| Solder mask | none |
| Ports | coax ports inside both connectors |
| Outer boundary | absorbing, first order |

### Before using it in a layout

- **Keep solder mask between the pad and the new ground.** The gap is only 0.5 mm, so solder could bridge it. The mask is not in the model.
- **Added vias:** 0.6 mm pads leave 0.05 mm to the edge of the top ground. Their holes are 0.3 mm from the L2 opening.

## Limits

- The December lines cover only 5.3–6.3 GHz.
- All launches are assumed identical. Solder joints vary.
- EMerge uses a simplified connector, and one value of εr.
- The S21 offset is a constant delay taken from the data. Its cause was not checked on the VNA.

**To confirm the phase,** add a line that ends in a short to ground on the next coupon, 7.4 mm after the pad centre, which is the middle of the 10 mm line. A short at the pad centre itself would not work: the launch reaches to the end of the taper, so it would be cut in half.

## Data and reproduction

Numbers: [metrics.json](assets/launch/metrics.json) (launch, track, checks, file hashes) and [improved_metrics.json](assets/launch/improved_metrics.json) (new launch, checks and mesh). Raw files: [December session](measurements/2026-12-13-remeasurements/). From `Frontend/emerge`:

```powershell
python -m coupon_10mm.report_launch   # figures and numbers, no EM solve
python -m coupon_10mm.report_launch_ground --mesh-views   # new launch: figures and numbers, no EM solve
python -m coupon_10mm.compare_launch_width       # plot of the opening width, no EM solve
python -m coupon_10mm.compare_launch_tolerance   # table of the checks, no EM solve
python -m unittest tests.test_coupler_core
```

The EMerge coupons are solved with `coupon_10mm.connector_model` and the options `--l2-opening 2.8 4.8 --frequency-grid flatness --mesh-profile refined --pcb-er 4.8 --stitched --solve`, plus `--extra-length 0`, `3.5` or `7`.

The new launch with rough copper and nickel is solved with the script below, once with `--extra-length 0` and once with `7`. It builds the mesh if it is missing:

```powershell
python -m coupon_10mm.launch_rough 2 5.65 --extra-length 0
```

Options for the checks: `--mesh-profile finer`, `--etch 0.0125`, `--connector-gap 0.3`, `--connector-y 0.15`. Today's launch is `2.8 4.8 --old-ground`. The smooth-copper rows use `connector_model` with `--launch-ground 0.5 --half --frequency-grid launch --mesh-profile refined --stitched`.
