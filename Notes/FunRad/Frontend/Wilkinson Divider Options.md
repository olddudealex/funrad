# Wilkinson Divider Options

The VCO output is now split twice: first between the PLL and the TX/LO path, then between TX and LO (see [[RF Architecture#VCO and PLL feedback|RF Architecture]]). So a small 1:2 divider is worth having. Three of them also make the [[#1:4 divider for the LO|1:4 divider]] for the receive channels.

**Chosen: shape E, the classic divider with round turns and a 2.5 mm gap, 7.4 × 3.3 mm, without solder mask on the lines.** It is in the library as `Wilkinson_1to2_5GHz8_7.4x3.3mm`.

## Shapes

All shapes are drawn at the same scale. The branches are quarter-wave lines of about 70 Ω. The black part is the 100 Ω resistor on the JLCPCB 0402 footprint.

![[wilkinson_outlines.png]]

| Shape | Size (mm) | Area | S11 (dB) | S21 (dB) | S22 (dB) | S32 (dB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A. Old part `Wilkinson1_2` | 5.9 × 5.3 | 32 mm² | -20.8 | -3.58 | -26.7 | -28.2 |
| B. Same ring, no input line | 3.5 × 6.3 | 22 mm² | -27.6 | -3.52 | -26.1 | -48.8 |
| C. Arms folded into 4 pieces | 2.6 × 4.5 | 11 mm² | -27.0 | -3.55 | -27.1 | -38.2 |
| D. Arms folded into 6 pieces | 3.0 × 3.4 | 10 mm² | -27.4 | -3.57 | -28.6 | -35.0 |
| **E. Classic, round turns, 2.5 mm gap** | **3.6 × 7.4** | **26 mm²** | **-32.2** | **-3.51** | **-26.1** | **-38.2** |

The sizes include 0.3 mm of output track; the footprint of shape E alone is 3.3 mm deep. Values at 5.8 GHz, all without solder mask. S11 is the reflection at the input, S22 at an output. S21 is the transmission to one output: an ideal divider gives -3 dB. S32 is the leakage between the two outputs. S21 includes about 0.2 dB from the feed tracks of the model, so the divider itself loses about 0.35 dB.

C and D are smaller, but their folds are only 0.28 to 0.4 mm apart and couple to each other. Shape E avoids that. It takes a little less area than the old part.

![[wilkinson_sparameters.png]]

The grey band is 5.7 to 5.9 GHz.

## Gap between the halves of a branch

The two halves of a branch run side by side, so they can couple. I calculated the coupling from the 2D field of two parallel tracks, 0.21 mm above the ground:

| Gap between the halves | Coupling |
| ---: | ---: |
| 0.42 mm (2 board heights) | -23 dB |
| 0.84 mm (4 board heights) | -33 dB |
| 1.26 mm (6 board heights) | -40 dB |
| **2.5 mm (12 board heights)** | **-58 dB** |

So at 2.5 mm the halves do not couple in practice. A first version with 0.84 mm was only 1.6 mm deep, but too narrow for the layout. A 3 mm gap gives practically the same results as 2.5 mm.

## Tolerances

One change at a time, at 5.8 GHz:

| Change | S11 (dB) | S21 (dB) | S22 (dB) | S32 (dB) |
| --- | ---: | ---: | ---: | ---: |
| Nominal | -33.4 | -3.52 | -25.9 | -35.9 |
| Tracks 25 µm narrower (over-etching) | -24.1 | -3.54 | -24.0 | -31.9 |
| Board Dk 4.3 | -29.8 | -3.51 | -27.8 | -52.1 |
| Board Dk 4.7 | -37.0 | -3.53 | -24.1 | -29.9 |
| Resistor inductance 0 nH (nominal 0.3) | -33.4 | -3.52 | -22.7 | -27.8 |
| Resistor inductance 0.6 nH | -33.3 | -3.52 | -29.0 | -37.1 |

All reflections stay at -22 dB or better and the isolation at -27 dB or better. The changes were not combined.

These runs use a coarser mesh. With coarse, normal and fine meshes, S11 is -33.4, -32.2 and -31.6 dB, and S32 is -35.9, -38.2 and -40.0 dB. So the mesh is good enough.

## 1:4 divider for the LO

The LO goes to four receive channels (see [[RF Architecture#LO distribution|RF Architecture]]). The 1:4 divider is made of three copies of shape E and two 50 Ω tracks with round bends:

![[wilkinson_1to4_outline.png|380]]

**Why three parts and not one?** Each 1:2 part contains its own resistor. JLCPCB places only one component per part, so a single 1:4 part with three resistors could not be assembled. The two tracks between the dividers are drawn on the board: 0.37 mm wide, equal lengths (4.8 mm in the simulation), no solder mask. The old part `Wilkinson1_4` (12.2 × 12.5 mm) has no pads for resistors, so its outputs would not be isolated. It is no longer used.

The whole structure was simulated together, at 5.8 GHz with a finer mesh:

| | At 5.8 GHz | Worst in 5.7 to 5.9 GHz |
| --- | ---: | ---: |
| Input reflection | -28.8 dB | -28.3 dB |
| Output reflection | -22.2 dB | -21.1 dB |
| Transmission to LO1, LO4 (ideal -6 dB) | -6.77 dB | -6.81 dB |
| Transmission to LO2, LO3 | -6.87 dB | -6.93 dB |
| Isolation LO1 to LO2, LO3 to LO4 | 35 dB | 33 dB |
| Isolation between the two pairs | 46 dB | 38 dB |

So it loses about 0.8 dB more than an ideal divider. The four outputs are equal within 0.1 dB and 1°.

![[wilkinson_1to4_sparameters.png]]

Solid lines: the whole 1:4 divider, simulated with a coarser mesh. Dashed lines: calculated from the 1:2 divider alone. They agree well, so the dividers hardly disturb each other at this distance (8.6 mm between PD5 and PD6). The grey band is 5.7 to 5.9 GHz.

**With the real amplifier at the input.** The isolation above needs 50 Ω at the input. The LO amplifier reflects part of the power, and this limits the isolation (worst phase):

| Source at the input | LO1 to LO2 | LO1 to LO3 |
| --- | ---: | ---: |
| Ideal 50 Ω | 35 dB | 46 dB |
| QPA9127 alone, 3 dB return loss | 16 dB | 16 dB |
| **QPA9127 with the 3.3 dB attenuator, 9.6 dB** | **21 dB** | **23 dB** |

**If the layout changes:** a different length of the two tracks is fine, as long as both are equal. 1 mm of difference gives about 13° between the two pairs of outputs.

## In the library

- Footprint `Wilkinson_1to2_5GHz8_7.4x3.3mm`: branches 0.18 mm wide (about 70 Ω) and 8.2 mm long, 2.5 mm between the halves. The tracks to its three pads are 0.37 mm wide (50 Ω). The resistor pads are part of it and are the same as `PCM_JLCPCB:R_0402`. The resistor is 100 Ω ±1%, LCSC C25076. Do not place a separate resistor.
- There is no solder mask on the branches. Only a strip of 0.15 mm stays around the resistor pads, so that solder does not run along the lines. The mask opening for the 50 Ω tracks is drawn on the board, not in the footprint.
- The footprint has a net tie for its three pads and a rule area that keeps the ground pour away from the branches.
- Symbol `Wilkinson_1to2_5GHz8`, same pins as `Wilkinson_1_2`.
- The old footprint `Wilkinson1_2` has no resistor pads. It stays in the library unchanged, but no divider uses it anymore: PD1 was replaced on 2026-12-30.

## Simulation

EMerge 3.0.10, 4-layer JLCPCB stack-up: 0.21 mm prepreg, Dk 4.5, loss tangent 0.02, 35 µm copper with nickel, rough underside. The resistor is a 100 Ω sheet with 0.3 nH in series. There is no solder mask in the model, as on the board.

The scripts are in `Frontend/emerge/wilkinson`: `coupling.py` for the 2D coupling, `batch.py` for the models, `report.py` for the figures. For the 1:4 divider: `four_way.py` for the model, `cascade.py` for the calculation from the 1:2 divider, `four_report.py` for the figures. The 1:4 model had 332 000 mesh cells at 5.8 GHz and 191 000 for the frequency sweep; at 5.8 GHz the two differ by less than 0.05 dB in transmission and by about 2 dB in input reflection.
