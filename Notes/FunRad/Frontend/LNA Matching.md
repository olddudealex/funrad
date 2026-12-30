# LNA Matching

Each receiver starts with a QPL9504 low-noise amplifier (LNA). At 5.8 GHz neither its input nor its output is 50 Ω. This note shows how both sides are matched with copper lines only.

**Chosen: one wide piece of line on each side, 1.6 × 0.8 mm at the input and 1.8 × 3.4 mm at the output.** Compared with plain 50 Ω lines, the gain rises from 18.0 to 21.4 dB. The noise figure of LNA and mixer together falls from 2.5 to 1.65 dB, which is about 5% more range. The lines are simulated in EMerge, the LNA comes from its datasheet. Nothing is measured yet.

![[images/lna/lna_match_dimensions.png|800]]

*The dashed pad is the RF pin, the cross marks its centre. All lengths start there.*

## Terms

- **Return loss** says how much weaker the reflected signal is than the arriving one. Higher is better.
- **Noise figure** says how much noise a stage adds. Lower is better.
- **Reflection** $\Gamma$ is another way to write an impedance: $\Gamma = \dfrac{Z-50}{Z+50}$. The Smith chart is the map of all $\Gamma$ values, with 50 Ω in the centre.

## Starting point

The QPL9504 datasheet (Rev. F, pages 3 and 4) gives these values for 5 V and 55 mA at 5.8 GHz, measured at the device leads:

| Value | Reflection | Impedance |
| --- | ---: | ---: |
| Input, $S_{11}$ | 0.457 ∠ 97° | 30 + j34 Ω |
| Output, $S_{22}$ | 0.750 ∠ 179° | 7.1 + j0.4 Ω |
| Source for the lowest noise, $\Gamma_{opt}$ | 0.32 ∠ -137° | 29 - j14 Ω |

The output is the worse side. It reflects more than half of the power:

$$|S_{22}|^2 = 0.75^2 = 56\%,\qquad -10\log_{10}(1-0.56)=3.6\ \text{dB of gain lost}$$

## What each side needs

**Output: highest gain.** The load at the pin should be the complex conjugate of the LNA output: the same resistance and the opposite reactance.

$$\Gamma_L = S_{22}^*$$

With the input match connected, the goal moves slightly, to 7 - j1 Ω.

**Input: lowest noise.** The noise figure depends on the source reflection $\Gamma_s$ that the LNA sees. The noise factor $F$ is the noise figure without dB, $NF = 10\log_{10}F$:

$$F = F_{min} + \frac{4\,r_n\,|\Gamma_s-\Gamma_{opt}|^2}{(1-|\Gamma_s|^2)\,|1+\Gamma_{opt}|^2}$$

At 5.8 GHz, $NF_{min}$ = 0.66 dB and $r_n$ = 0.058. The highest gain would need 27 - j37 Ω, the lowest noise needs 29 - j14 Ω. These are different points, so the input cannot have both.

**No load-pull is needed.** Load-pull means changing the load and measuring gain and power each time. It is used for power amplifiers, where the S-parameters change with power. This LNA gives at most about -5 dBm and compresses at about +18 dBm, so the datasheet table is valid.

## How a wide line matches

A line of impedance $Z_1$ and electrical length $\theta$ changes the load $Z_L$ to:

$$Z_{in}=Z_1\,\frac{Z_L+jZ_1\tan\theta}{Z_1+jZ_L\tan\theta}$$

To turn $Z_L=R+jX$ into exactly $Z_0$ = 50 Ω with one piece of line, both values are fixed:

$$Z_1^2=Z_0R-\frac{Z_0X^2}{Z_0-R},\qquad \tan\theta=\frac{Z_1\,(Z_0-R)}{Z_0\,X}$$

A quarter wave, $\theta$ = 90°, is the special case for $X$ = 0.

### Output

The wide piece cannot start at the pin, because the neighbouring pads are in the way. A 0.25 mm wide neck comes first. In the simulation it acts like 12° of 60 Ω line and adds about +j13 Ω. The formula then gives about 13 Ω and 41°.

I used 1.8 mm width, which is 16 Ω and 45°. The LNA then sees 9 Ω instead of 7 Ω. This costs only 0.1 dB of gain, and the piece stays narrower.

![[images/lna/smith_output.png|600]]

1. **1 to 2, wide piece.** It moves 50 Ω down to 10 - j13 Ω.
2. **2 to 3, neck.** It removes the reactance. The LNA sees 9 Ω, very close to the goal.

### Input

For 30 + j34 Ω the formula gives a negative $Z_1^2$. **So one piece of line cannot match this input perfectly.** The wide piece does something else here. It is only about 15° long, and a short wide line acts mostly like a small capacitor to ground:

$$C\approx\frac{\tan\theta}{\omega Z_1}\approx 0.4\ \text{pF}$$

Together with the neck it moves the source close to the lowest-noise point.

![[images/lna/smith_input.png|600]]

1. **1 to 2, wide piece.** It moves 50 Ω to 34 - j21 Ω.
2. **2 to 3, neck.** The LNA sees 31 - j12 Ω. Here its noise figure is 0.66 dB, the lowest possible value.

*In both charts the end point is simulated. The path is calculated with the line formula, with lengths adjusted to end at this point.*

The input return loss stays at only 8 dB. A better value needs about 13 mm of line. At 0.03 dB/mm this line would add about 0.4 dB of noise, more than the match can save.

## The simulated model

![[images/lna/model_output_3d.png|800]]

*Output side.*

![[images/lna/model_input_3d.png|800]]

*Input side.*

- **Board:** 0.21 mm prepreg, Dk 4.5, loss tangent 0.02, solid ground below.
- **Copper:** 35 µm with nickel on top and rough underside, no solder mask on the lines.
- **Capacitors:** 0402 pads with a sheet of 3.3 pF, 0.25 nH and 0.3 Ω. They block the DC voltage of the pins.
- **Choke:** its 0402 pad and a sheet of 12 nH to ground, with its own resonance at 5.5 GHz. This is the same type as on the VGA page.
- **LNA:** not in the model. Its datasheet table is connected afterwards at the centre of the pin pad. The 2 mm of track before this point are removed by calculation.

The capacitor and the choke sit on the 50 Ω side, where they affect the match least.

![[images/lna/model_output_mesh.png|700]]

![[images/lna/model_input_mesh.png|700]]

*The mesh on the copper and the board, seen from above.*

## Results at 5.8 GHz

| Version | Gain | Input return loss | Output return loss | Noise figure, LNA | Noise figure, LNA + mixer |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plain 50 Ω lines | 18.0 dB | 7.0 dB | 3.5 dB | 0.89 dB | 2.50 dB |
| Input piece only | 18.4 dB | 9.3 dB | 3.4 dB | 0.83 dB | 2.34 dB |
| Output piece only | 20.9 dB | 6.0 dB | 25 dB | 0.89 dB | 1.79 dB |
| **Both pieces** | **21.4 dB** | **8.1 dB** | **22 dB** | **0.83 dB** | **1.65 dB** |

All versions include the capacitors, the choke and the line loss. The input side loses 0.17 dB, the output side 0.48 dB.

**Most of the benefit comes from the output.** More LNA gain makes the noise of the mixer less important:

$$F = F_{LNA}+\frac{F_{mixer}-1}{G_{LNA}}$$

with 15.5 dB noise figure for the ADL5380.

![[images/lna/lna_match_frequency.png|800]]

In the radar band, 5.725–5.875 GHz, the gain is 21.0–21.7 dB and the output return loss at least 17 dB.

### Line to the mixer

The LNA output and the mixer input (about 9.5 dB return loss) reflect into each other. So the gain depends on the length of the line between them:

![[images/lna/lna_line_to_mixer.png|700]]

With a plain line the gain could be anywhere from 16.1 to 20.1 dB. With the output piece it stays between 20.6 and 21.1 dB.

## How the sizes were found

| Step | Output | Input |
| --- | ---: | ---: |
| Line formulas | 1.5 × 5.0 mm | 1.6 × 1.2 mm |
| After EMerge | 1.8 × 3.4 mm | 1.6 × 0.8 mm |

The first sizes gave only 10 dB output return loss at 5.8 GHz in EMerge. The steps in width, the capacitor pads and the choke pad were not in the formulas. Nine output versions and seven input versions led to the final sizes.

## Checks

**Datasheet table.** I calculated Qorvo's 5–6 GHz evaluation board from the same table. Its two line lengths and the pad capacitance are not given, so I fitted them. At 5, 5.5 and 6 GHz the gain then agrees within 1.5 dB and the return losses within about 3 dB.

**Mesh.** With 60,000, 95,000 and 145,000 mesh cells at the output (39,000 to 95,000 at the input), the gain changes by 0.02 dB and the output return loss by 0.1 dB.

**Stability.** From 1 to 6 GHz the stability factor $K$ is at least 1.28. Above 1 the LNA cannot oscillate with any passive source and load (the second condition, $|\Delta|<1$, is met too). The datasheet has no S-parameters above 6 GHz.

**One change at a time**, on both sides together:

| Change | Gain | Input return loss | Output return loss | Noise figure, LNA |
| --- | ---: | ---: | ---: | ---: |
| Nominal | 21.4 dB | 8.1 dB | 22 dB | 0.83 dB |
| Board Dk 4.3 | 21.4 dB | 8.3 dB | 21 dB | 0.83 dB |
| Board Dk 4.7 | 21.3 dB | 7.9 dB | 21 dB | 0.84 dB |
| Copper 50 µm narrower | 21.2 dB | 7.8 dB | 20 dB | 0.85 dB |
| Capacitors 2.7 pF | 21.3 dB | 7.9 dB | 21 dB | 0.86 dB |
| Capacitors 0.35 nH | 21.4 dB | 8.4 dB | 23 dB | 0.83 dB |
| Choke resonance 8 GHz | 21.4 dB | 8.1 dB | 22 dB | 0.83 dB |

**All tolerances together**, 20,000 random cases:

| Value | Worst 5% | Middle | Best 5% |
| --- | ---: | ---: | ---: |
| Gain | 20.7 dB | 21.2 dB | 21.8 dB |
| Input return loss | 6.2 dB | 7.9 dB | 9.9 dB |
| Output return loss | 11 dB | 17 dB | 29 dB |

The LNA itself causes most of this spread, not the lines.

## Alternatives

| Option | Result | Decision |
| --- | --- | --- |
| Qorvo's circuit, 0.2 and 0.5 pF to ground | Input about 16 dB, output about 7.5 dB, gain about 21 dB (read from the datasheet) | Tiny capacitors on the 5.8 GHz line, their tolerance is up to 25% |
| Plain lines and a 3 dB attenuator after the LNA | About 3.4 dB noise figure with the mixer (calculated, with the input matched) | Costs too much noise |
| Output matched with open stubs | Two stubs of about 4 mm (calculated) | Larger than the wide piece |
| Input matched with a long line | Return loss about 15 dB (calculated without loss) | About 13 mm of line, its loss adds noise |
| **One wide piece on each side** | **21.4 dB gain, 1.65 dB noise figure with the mixer** | **Chosen** |

## For the schematic and the layout

![[images/lna/smith_input_for_schematic.png|300]] ![[images/lna/smith_output_for_schematic.png|300]]

*Small versions for the schematic page, 56 mm wide.*

- Each piece is one library part, so nobody changes the size by accident:
  - input: symbol `LineMatch_QPL9504_In_5GHz8`, footprint `LineMatch_QPL9504_In_5GHz8_1.6x0.8mm`
  - output: symbol `LineMatch_QPL9504_Out_5GHz8`, footprint `LineMatch_QPL9504_Out_5GHz8_1.8x3.4mm`
- On the RX channel page they are the parts with the value "Line match". Put the origin of each footprint on the centre of its LNA pad. The places of the capacitors and the choke are drawn on the F.Fab layer.
- An independent check compared the copper with the simulated model. The only difference is the output capacitor: it sits 0.05 mm further out, so that it does not touch the area of the choke.
- The gap between the wide piece and the neighbouring LNA pads is 0.15 mm.
- Keep the 3.3 pF capacitors and the choke at the simulated positions.
- The far end of the choke needs a bypass capacitor to ground directly at its pad. In the simulation this end is a perfect ground.
- Use 3.9 kΩ at pin 1 as on Qorvo's board. The table is only valid for 55 mA.
- Use the same layout for all four channels.
- No solder mask and no copper pour directly beside the pieces, as for the other 5.8 GHz lines.

## Effect on the receiver

- **The simulator, the workbook and [[RF Calculations]] still use 17.9 dB gain and 0.66 dB noise figure.** The new working values are 21.4 dB and 0.83 dB.
- **TX leakage:** with 2 dB TX attenuation and 35 dB TX–RX isolation, the leakage reaches about 2.8 V peak at the ADC, whose limit is 4.1 V. So it still fits, with about 3 dB of margin.
- **Close targets** also arrive 3.5 dB stronger. The nearest range must be recalculated.

## How it was done

| Step | Tool |
| --- | --- |
| LNA values | QPL9504 datasheet, Rev. F |
| First sizes and alternatives | Python with NumPy, line formulas |
| Final sizes and tolerances of the lines | EMerge 3.0.10, 3D field simulation |
| Figures | Python with Matplotlib and PyVista |

The simulation is in `Frontend/emerge/lna_match`: `model.py` is the model, `analyse.py` connects the LNA, `report.py` and `picture3d.py` make the figures, `qorvo_board.py` is the test with Qorvo's board.

**Assumed tolerances:** LNA ±20% resistance on both sides, ±6 Ω reactance at the input and ±3 Ω at the output, ±0.2 mm for the position of the pin, Dk ±0.2, copper 0 to 50 µm narrower, capacitors ±0.25 pF and ±0.1 nH, choke resonance 5.5 to 8 GHz.

**Limits:**

- The datasheet does not say exactly where the "device leads" are. I assumed the centre of the pads.
- The LNA tolerance is my assumption. The datasheet gives only typical values.
- The neighbouring pads and the ground connection of the LNA are not in the model.
- The choke model is an estimate from its inductance and resonance.
- The noise of the mixer is added as if the mixer saw 50 Ω.
