# Power Detector Matching

Two AD8318 power detectors measure the transmitted and the reflected power behind the [[Half-wave Coupler Design|half-wave coupler]]. At 5.8 GHz their input is far from 50 Ω. This note shows how it is matched, which alternatives I compared, and which tools were used.

**Chosen for each detector: a match made only of copper lines, followed by a 10 dB resistor attenuator.** The coupler then sees about 29 dB return loss, and 27 dB in the worst cases. The lines are simulated in EMerge, the attenuator is calculated. Nothing is measured yet.

Return loss says how much weaker the reflected signal is than the arriving one. Higher is better.

![[images/power-detector/line_match_dimensions.png|800]]

## Why the match matters

The coupler separates the forward power (pin 4, detector U6) from the reflected power (pin 3, detector U5). The two pins are the two ends of the same track. If U6 reflects a part of its signal, that part runs back along this track and arrives at U5, where it looks like power reflected by the antenna.

So the return loss at U6 limits the measurement just like the directivity of the coupler does. In simulation the coupler has 30–35 dB directivity. The goal was a detector that is not clearly worse than that.

## Starting point

The AD8318 datasheet (Rev. E, Table 4) gives the reflection of the bare input at 5800 MHz:

- S11 = -0.326 - j0.286. This is 22 - j16 Ω, or 7 dB return loss.
- The datasheet circuit adds 52.3 Ω to ground. That works at low frequencies, where the input has a high impedance. At 5.8 GHz the input is already below 50 Ω, so the resistor makes it worse: 6 dB.

## Matching on the Smith chart

![[images/power-detector/smith.png|600]]

1. **1 to 2, line.** A 50 Ω line turns the point around the centre of the chart. After 3.9 mm it reaches the dashed circle at 26 + j25 Ω. From every point on this circle, one part to ground leads to 50 Ω.
2. **2 to 3, open stubs.** A short line with an open end works like a small capacitor to ground. Two stubs of 1.9 mm bring the point to 50 Ω. Two short stubs, one on each side, take less length than a single one of about 3.5 mm.
3. **Attenuator.** It covers what is left. A reflection passes it twice, so 10 dB of attenuation adds up to 20 dB of return loss. Its own reflection limits the total to about 30 dB.

## Why one capacitor stays

The AD8318 input carries a DC voltage, and the attenuator resistors go to ground. So a capacitor has to block the DC. It sits behind the match, on the 50 Ω side, and does no matching.

3.3 pF fits well there: with its own inductance of about 0.25 nH it is nearly a plain connection at 5.8 GHz. A wrong part does little harm. With 100 pF instead, the match alone would still have 22 dB, and the attenuator improves that further.

The stubs are open and not grounded for the same reason: a grounded stub would short the DC voltage of the input.

## The simulated model

![[images/power-detector/model_3d.png|800]]

- **Board:** 0.21 mm prepreg, Dk 4.5, loss tangent 0.02, solid ground below.
- **Copper:** 35 µm with nickel on top and rough underside, no solder mask on the lines.
- **Capacitor:** its real 0402 pads, with a sheet of 3.3 pF, 0.25 nH and 0.3 Ω between them.
- **Ports:** 50 Ω tracks on both sides. The 2 mm of track before pin 14 are removed from the result by calculation.
- **Chip:** not in the model. Its datasheet reflection is connected afterwards at the centre of the pin 14 pad.

![[images/power-detector/model_mesh.png|700]]

*The mesh on the copper and the board, seen from above.*

## Results

![[images/power-detector/line_match_frequency.png|700]]

*The match alone, without the attenuator, with the nominal chip. The dots are simulated, the line connects them.*

In the radar band, 5.725–5.875 GHz, the match has at least 34 dB. The structure with the capacitor loses about 0.4 dB.

**How the lengths were found.** Simple line formulas gave 4.15 and 2.05 mm. The simulation showed 22 dB for them, because the junction, the open ends and the capacitor pads add a little capacitance. Two more simulations, each with one length changed, showed the correction: 3.9 and 1.9 mm.

**Mesh check:** 48, 48 and 45 dB with 64,000, 95,000 and 145,000 mesh cells. At this level the differences are tiny, so the mesh is good enough.

**One change at a time**, match alone at 5.8 GHz:

| Change | Return loss |
| --- | ---: |
| Nominal | 48 dB |
| Board Dk 4.3 / 4.7 | 31 / 31 dB |
| Tracks 25 / 50 µm narrower | 36 / 28 dB |
| Capacitor 2.7 pF | 34 dB |
| Capacitor 100 pF | 22 dB |
| Capacitor inductance 0.15 / 0.35 nH | 30 / 28 dB |

The largest uncertainty is not in the table: the chip itself. With ±20% resistance and ±6 Ω reactance, the match alone falls to about 21 dB, and 15 dB in the worst cases. That is why the attenuator stays.

## Alternatives

![[images/power-detector/options.png|800]]

*The bars show the range from the worst 5% to the best 5% of 40,000 random cases, the dots show the middle. The grey band is the directivity of the coupler.*

| Option | Typical (worst) | Decision |
| --- | ---: | --- |
| Datasheet circuit, 52.3 Ω and 1 nF | 6 (5) dB | Made for low frequencies |
| 10 dB attenuator only | 26 (23) dB | Simple and close, but worse than the coupler |
| 1.2 nH coil + 1 pF | 17 (10) dB | The coil is hard to find, and the result depends on both parts |
| Grounded track + 1 pF | 17 (9) dB | Depends on the exact capacitor |
| Grounded track + 1 pF + 10 dB | 29 (25) dB | Good, but still depends on the capacitor |
| Lines only | 21 (15) dB | Too sensitive to the chip |
| Lines + 6 dB | 28 (23) dB | Worst case lower |
| **Lines + 10 dB** | **29 (27) dB** | **Chosen** |

**Why no capacitor or coil in the match?**

- Their value has a tolerance: ±0.25 pF is already 25% of 1 pF.
- They have inductance of their own. My first version had 2.7 pF, calculated as an ideal part. A real 2.7 pF part in 0402 resonates at about 6.1 GHz, so at 5.8 GHz it does almost no matching. The [Johanson S-series datasheet](https://www.montana.edu/aolson/ee433/Johanson_S-Series.pdf) shows this: 1 pF in 0402 resonates at about 10 GHz, which means 0.25 nH.
- The assembler can fit a part from another maker, with other properties. Copper lines always come out the same, within the etching tolerance.

**Why not more than 10 dB?** The attenuator resistors have some inductance too. Even a perfect 50 Ω behind the attenuator would give only about 30 dB. More attenuation would mostly cost signal.

## Is there enough signal?

U6 gets the PA output power minus 30 dB: 20 dB from the coupler and 10 dB from the attenuator. The match takes about 0.4 dB more.

| TX setting | Power at U6 |
| --- | ---: |
| Maximum | -21 dBm |
| Far target | -29 dBm |
| Close target | -46 dBm |

The datasheet circuit loses 3.4 dB at the chip input at 5.8 GHz. The match recovers this, so the detector range moves down to about -61 to -4 dBm. All three levels fit. The reflected power at U5 is much smaller, so measure the antenna match at a high TX setting.

## In KiCad

The line and its two stubs are one library part, so nobody changes the lengths by accident: symbol `LineMatch_AD8318_5GHz8`, footprint `LineMatch_AD8318_5GHz8_L3.9mm`. On the Power Detector page these are TL1 and TL2. An independent check found the copper of the footprint equal to the simulated copper.

For the layout:

- Put the origin of the line match on the centre of the pin 14 pad, with the line pointing away from the chip.
- Put the 3.3 pF capacitor (C30, C37) on the outline drawn on F.Fab. Its first pad starts 0.3 mm behind the stubs.
- Keep other tracks and parts 0.6 mm away from the line and the stubs. This includes the 1 nF capacitor of pin 15: move it a little to the side.
- Attenuator: 75 Ω in series, 100 Ω to ground on both sides, 10.1 dB. Each 100 Ω resistor needs its own ground via directly at the pad.
- No copper pour beside the lines. The footprint contains this rule area.

## How it was done

| Step | Tool |
| --- | --- |
| Input impedance, detector range | AD8318 datasheet, Rev. E |
| First lengths, comparison of the alternatives | Python with NumPy, line and circuit formulas |
| Final lengths, tolerances of the lines | EMerge 3.0.10, 3D field simulation |
| Figures | Python with Matplotlib and PyVista |
| Schematic page | KiCad 10 with the Konnect tools |

The simulation is in `Frontend/emerge/detector_match`: `model.py` is the model, `analyse.py` connects the chip, `report.py` and `picture3d.py` make the figures. The older versions are calculated in `Frontend/kicad/Frontend_scripts/power_detector_match.py`.

**Assumed tolerances:** chip ±20% resistance and ±6 Ω reactance, ±0.3 mm for the start of the line, Dk ±0.2, tracks 0 to 50 µm narrower, capacitor ±0.25 pF and ±0.1 nH, resistors ±1%, any track length between match and attenuator.

**Limits:**

- The datasheet does not say exactly where on the board its S11 was measured. I assumed the centre of the pin 14 pad.
- The chip tolerance is my assumption. The datasheet gives only typical values.
- The neighbouring pins and the chip package are not in the model.
- The inductance (0.3 nH) and capacitance (0.03 pF) of the resistors and the via (0.1 nH) are estimates.
