---
title: Half-wave Coupler Design
---

# Half-wave coupler

**A half-wave coupler does the job of the comb coupler without any fine copper.** In simulation with rough copper and nickel it has 30–35 dB directivity in the 5.725–5.875 GHz band, with the 20 dB coupling that the radar simulation assumes. If the etching takes 25 µm off the width, it keeps 24–33 dB, while the comb coupler drops to 20 dB.

The price: it is longer, loses about 0.3 dB more, couples 4.4 dB less, and its best directivity covers a narrower range. It has not been built or measured yet.

| Word | Meaning |
|---|---|
| Coupling | Signal at the coupled port, compared with the input. |
| Directivity D | Coupled signal minus isolated signal, in dB. Higher is better. |

## 1. What it looks like

![Half-wave coupler and the original comb coupler at the same scale](assets/half_wave_short/layout.png)

*Both couplers at the same scale. In the half-wave coupler the coupled signal comes out at the far end, P4. In the comb coupler it comes out next to the input, P3.*

## 2. Why a half wavelength

Two tracks side by side carry two kinds of waves, which travel at slightly different speeds. In a quarter-wave coupler this difference spoils the isolation, and the combs have to correct it. In a half-wave coupler **the speed difference makes the coupling**: at half a wavelength the unwanted signal at P3 nearly cancels, while the two waves arrive at P4 with different phases. So no combs are needed.

Try it with sliders, including the derivation: **[coupled lines — length, speed and direction](../../Reports/coupled-line-length.interactive.htm)**.

## 3. Why these dimensions

| Dimension | Value | Reason |
|---|---:|---|
| Track width | 0.37 mm | About 50 Ω on this board, the same as the feed tracks, so there is no step in width. |
| Gap | 0.43 mm | Sets the coupling: 20 dB, as the radar simulation assumes. It is four times wider than the comb slots, so easy to etch. |
| Length | 13.6 mm | Puts the best directivity at 5.8 GHz. Half a wavelength is 14.0 mm, but the slanted ends also couple a little, so the best length is shorter. |

The search started from the earlier version with a 0.60 mm gap, which coupled 2.4 dB too weakly:

![Decision tree of the search](assets/half_wave_short/decision_tree.png)

*Peak = frequency with the best directivity; it should be at 5.8 GHz. D in the band = lowest and highest directivity from 5.725 to 5.875 GHz. Peaks below 5.65 or above 5.95 GHz are estimated, because they lie just outside the simulated frequencies.*

Two rules from this search, for later changes:

- **Gap sets the coupling:** 0.02 mm less gap gives about 0.3 dB more.
- **Length sets the best frequency:** 0.1 mm longer moves it down by about 0.04 GHz.

## 4. What was simulated

EMerge, open board without a lid, 50 Ω at all ports. Board: 7628 prepreg, 0.21 mm to the ground plane, 35 µm copper, loss factor 0.02.

- **Normal case:** Dk 4.5, rough copper and nickel, as found with the [coupon](../Coupon/14_ROUGHNESS_AND_NICKEL.md).
- **Changes, one at a time:** Dk 4.3 and 4.7, tracks 25 and 35 µm narrower (with the gap wider by the same amount).
- **Finer mesh**, to see how far the numbers can be trusted.
- **Bad matching:** calculated from the simulated S-parameters.

## 5. Results

![S-parameters and directivity of the half-wave coupler](assets/half_wave_short/results.png)

*Dots are simulated frequencies, lines are calculated between them. Grey area: 5.725–5.875 GHz. The 35 µm case was simulated only from 5.65 to 5.95 GHz.*

| Half-wave coupler | Coupling | Through loss | Directivity in the band |
|---|---:|---:|---:|
| **Chosen design** | **−20.0 dB** | **0.90 dB** | **30–35 dB** |
| Tracks 25 µm narrower | −20.3 dB | 0.90 dB | 24–33 dB |
| Tracks 35 µm narrower | −20.5 dB | 0.90 dB | 22–29 dB |
| Finer mesh | −20.0 dB | 0.90 dB | 29–34 dB |
| Earlier version, gap 0.60 mm | −22.4 dB | 0.87 dB | 32–41 dB |

- **There is one best frequency**, here 5.80 GHz. Any change moves it: 25 µm of etching moves it to about 5.93 GHz.
- **Coupling and loss hardly depend on etching.** Roughness and nickel cause about 0.25 dB of the loss (simulated on the earlier version).
- **The stronger coupling costs some directivity:** at best 35 dB instead of 41 dB. Bad matching hides this difference anyway, see section 7.

## 6. Comparison with the original quarter-wave coupler

Theory only: the same simulation method, copper and Dk for both.

![Directivity of both couplers over frequency](assets/half_wave_short/comparison.png)

*For the comb coupler, only the comb fingers are narrower, as seen in the [photos](Coupler%20Connector%20De-embedding.md#36-the-comb-fingers-are-too-narrow). For the half-wave coupler, the tracks are.*

| At 5.8 GHz, rough copper and nickel | Half-wave | Comb, quarter-wave |
|---|---:|---:|
| Finest copper or gap | **0.37 mm** | 0.10 mm |
| Length with feeds | 25.1 mm | **13.1 mm** |
| Coupling | −20.0 dB | −15.5 dB |
| Through loss, with feeds | 0.90 dB | **0.61 dB** |
| Directivity in the band, as drawn | **30–35 dB** | 27 dB |
| Directivity in the band, copper 25 µm narrower | **24–33 dB** | 20 dB |
| Lowest directivity, 5.3–6.3 GHz, as drawn | 15 dB | **25 dB** |

**The half-wave coupler is better near 5.8 GHz and when the etching is not exact. The comb coupler is better over a wide range**, and it is smaller. Our radar needs only the narrow band.

The etched case is also pessimistic for the half-wave coupler: in the photos the comb fingers lost about 25 µm, but the 0.37 mm tracks showed no clear change (at most about 15 µm).

## 7. Sensitivity

![Directivity for other Dk, etching and matching](assets/half_wave_short/sensitivity.png)

*Left: the bar shows the range of D within the band. Right: line = typical value at 5.8 GHz, shaded = 90 % of all phases of the reflections.*

**Dk.** With Dk 4.3 or 4.7 the half-wave coupler still has at least 22 dB. The comb coupler has 23 dB with 4.3 and at least 32 dB with 4.7.

**Etching.** At least 24 dB with 25 µm and 22 dB with 35 µm, against 20 and 17 dB for the comb. A low Dk and narrow tracks move the best frequency in the same direction. Together they could give about 18 dB; this is estimated by shifting the curve, not simulated.

**Bad matching is the biggest problem, and it hits both couplers equally.** A reflection behind P2 travels backwards through the coupler and comes out at the isolated port, and no coupler can tell the difference:

| Return loss at P2, P3 and P4 | Half-wave, typical (90 % range) | Comb, typical (90 % range) |
|---:|---:|---:|
| 30 dB | 28 dB (23–38) | 26 dB (20–36) |
| 20 dB | 18 dB (14–34) | 18 dB (13–30) |
| 15 dB | 13 dB (10–31) | 13 dB (9–28) |
| 10 dB | 8 dB (5–26) | 8 dB (4–25) |

With the SMA launches of our present test boards, and perfect loads, the half-wave coupler would show only about 12 dB and the comb 10 dB. **So a new test board needs a better launch as well**, otherwise it cannot show the difference.

## 8. Data

Numbers: [metrics.json](assets/half_wave_short/metrics.json). The earlier studies (ports, mesh, metal lid, field pictures) are in the [archived full version](Archive/Half-wave%20Coupler%20Design%20full%20version.md).

From `Frontend/emerge`; the first command needs about 15 GB of memory and about a minute per frequency:

```powershell
.\.venv-emerge3\Scripts\python.exe -m half_wave.plain NAME --gap 0.43 --length 13.6 --feed-spacing 6 --feed 3 --port-width 5 [--etch 0.0125] [--er 4.3]
.\.venv\Scripts\python.exe -m reports.half_wave_report    # numbers and plots, no field simulation
.\.venv\Scripts\python.exe -m reports.half_wave_tree      # decision tree
```
