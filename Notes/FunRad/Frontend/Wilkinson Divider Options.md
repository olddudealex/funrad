# Wilkinson Divider Options

The VCO output is now split twice: first between the PLL and the TX/LO path, then between TX and LO (see [[RF Architecture#VCO and PLL feedback|RF Architecture]]). So a small 1:2 divider is worth having.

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

## In the library

- Footprint `Wilkinson_1to2_5GHz8_7.4x3.3mm`: branches 0.18 mm wide (about 70 Ω) and 8.2 mm long, 2.5 mm between the halves. The tracks to its three pads are 0.37 mm wide (50 Ω). The resistor pads are part of it and are the same as `PCM_JLCPCB:R_0402`. The resistor is 100 Ω ±1%, LCSC C25076. Do not place a separate resistor.
- There is no solder mask on the branches. Only a strip of 0.15 mm stays around the resistor pads, so that solder does not run along the lines. The mask opening for the 50 Ω tracks is drawn on the board, not in the footprint.
- The footprint has a net tie for its three pads and a rule area that keeps the ground pour away from the branches.
- Symbol `Wilkinson_1to2_5GHz8`, same pins as `Wilkinson_1_2`.
- The old footprint `Wilkinson1_2` has no resistor pads. It stays in the library unchanged. The second divider PD1 still uses it.

## Simulation

EMerge 3.0.10, 4-layer JLCPCB stack-up: 0.21 mm prepreg, Dk 4.5, loss tangent 0.02, 35 µm copper with nickel, rough underside. The resistor is a 100 Ω sheet with 0.3 nH in series. There is no solder mask in the model, as on the board.

The scripts are in `Frontend/emerge/wilkinson`: `coupling.py` for the 2D coupling, `batch.py` for the models, `report.py` for the figures.
