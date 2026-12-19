# Launch S-parameters: measured versus EMerge

**One launch reflects about 20% of the wave amplitude at 5.8 GHz (−14 dB), in both measurement and EMerge.** The size agrees; the phase does not. Seen from the track, it is 67° measured and 20° simulated.

| One launch at 5.8 GHz | Measured | Spread over line choices | EMerge |
|---|---:|---:|---:|
| S11, seen from the cable | −17.4 dB | −19.2 … −15.9 | −13.9 dB |
| **S22 = $e_{11}$, seen from the track** | **−14.2 dB** | −16.1 … −12.3 | **−13.8 dB** |
| S22 phase | 67° | 55 … 76° | 20° |
| S21, one pass | +0.1 dB | −0.2 … +0.3 | −0.28 dB |

## What "one launch" means

![One launch: hardware, reference planes and S-parameters](assets/launch/launch_planes.png)

The launch is everything between the cable and the plain track: SMA connector, solder joint, pad and taper. It is described as a block with two sides:

- **S11** is the reflection seen from the cable.
- **S22** is the reflection seen from the track. The coupler report calls it $e_{11}$.
- **S21** is the transmission through the launch.

The track side is referenced to the **pad centre** and to the track's own impedance, not exactly 50 Ω. The revision B launch is used: 2.8 × 4.8 mm opening in L2.

S22 can be compared in size and phase. **S11 can be compared in size only**, because the EMerge port sits inside the connector barrel, while the VNA is calibrated at the SMA plane. For the same reason S21 is compared in dB only.

## Comparison

![S11, S22 and S21 of one launch](assets/launch/launch_comparison.png)

Blue band: the result for each choice of line coupons. It shows sensitivity to the choice; it is not a statistical error bar. Grey: 5.725–5.875 GHz.

![S22 on a Smith chart](assets/launch/launch_smith.png)

| Measured / EMerge | 5.725 GHz | 5.8 GHz | 5.875 GHz |
|---|---:|---:|---:|
| S11, dB | −17.7 / −14.0 | −17.4 / −13.9 | −18.4 / −13.9 |
| S22, dB | −15.3 / −14.0 | −14.2 / −13.8 | −14.8 / −13.7 |
| S22, phase | 81° / 20° | 67° / 20° | 68° / 21° |
| S21, dB | −0.23 / −0.26 | +0.12 / −0.28 | −0.35 / −0.32 |

- **S22 size agrees** within the measurement spread across the operating band.
- **S22 phase differs by 47–61°.** This is far more than the spread between line choices. At 5.8 GHz it corresponds to moving the reflection by about 1.8 mm along the track.
- **S11 is 3–5 dB lower in the measurement.** For a launch with little loss, S11 and S22 should be almost equal, as they are in EMerge. The measured pair is not, which points to an error in the measurement or its model.
- **S21 cannot rise above 0 dB.** The measured ripple of about ±0.3 dB is therefore an error, not a property of the launch.

**Why this matters:** the directivity calculated for the coupler changes from about 10 dB to 16–20 dB when the measured $e_{11}$ is replaced by the EMerge one. See [the coupler report](../Coupler/Coupler%20Connector%20De-embedding.md#34-how-much-the-launch-phase-matters).

## How the numbers were obtained

**Measurement.** The 10, 40 and 90 mm lines from the December session are fitted with one shared launch. The [coupler report](../Coupler/Coupler%20Connector%20De-embedding.md#2-from-travelling-waves-to-the-model) derives the equations.

**EMerge.** The same idea is used: two coupons that differ only in track length, here 10 and 17 mm, give the launch and the track. The connector model is the one from [report 04](04_COAX_RESULTS.md), with εr = 4.8.

**Check of the method.** The launch found from these two coupons predicts a third EMerge coupon (13.5 mm) that was not used. The largest error is 0.005 in S11 and 0.003 in S21, against a launch reflection of 0.20.

### Added ground vias

The simulated pair has extra ground vias beside the track. **The real boards do not have them.** Without them, the 17 mm model loses about 10% more power near 5.8 GHz, and the two coupons no longer share the same launch:

![Power lost in the simulated coupons with and without added vias](assets/launch/plane_resonance.png)

Because vias between the ground planes remove the peak, it is most likely a resonance between those planes. The measured 10, 40 and 90 mm boards also have no vias along the track. If they resonate too, each one has a slightly different launch, and the fit is affected. This is a possible cause of the phase difference, **not a proven one**: the measured ripple occurs at the same frequencies on all three lengths, which points to the VNA or cables instead.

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
| $\varepsilon_\mathrm{eff}$ | 3.44 | 3.58 |
| Loss, dB/cm | 0.42 | 0.24 |

The real track is faster and has more loss than this model. A different track impedance would also change $e_{11}$, so part of the phase difference may come from there.

## Limits

- The December lines cover only 5.3–6.3 GHz.
- All launches are assumed identical. Solder joints vary.
- EMerge uses a simplified connector, and one value of εr.

**To settle the phase,** add a short or an open at the pad centre on the next coupon. It gives the phase of $e_{11}$ without relying on line lengths.

## Data and reproduction

Numbers: [metrics.json](assets/launch/metrics.json) (launch, track, checks, file hashes). Raw files: [December session](measurements/2026-12-13-remeasurements/). From `Frontend/emerge`:

```powershell
python -m coupon_10mm.report_launch   # figures and numbers, no EM solve
python -m unittest tests.test_coupler_core
```

The EMerge coupons are solved with `coupon_10mm.connector_model` and the options `--l2-opening 2.8 4.8 --frequency-grid flatness --mesh-profile refined --pcb-er 4.8 --stitched --solve`, plus `--extra-length 0`, `3.5` or `7`.
