# Why the substrate looks like Dk 4.76

**Rough copper and nickel can make the board look like it has a higher Dk. With assumed typical values, they could explain most of the difference between 4.5 and 4.76.** We can't prove it: our measurements can't separate roughness from a real higher Dk, and a wider sweep wouldn't either.

**For a single track, a higher Dk is a good replacement.** Dk 4.76–4.8 with smooth copper gives the delay we measured. The track impedance may then be 2–2.5 Ω higher than the model says.

**For the coupler it isn't.** With the same delay on a plain track, the comb coupler gets a different isolation. The cause is the nickel, not the roughness. See [Does it also work for the coupler?](#does-it-also-work-for-the-coupler)

## What was measured

The delay of the revision B lines gives $\varepsilon_\mathrm{eff}=3.46$ at 5.8 GHz ([report 13](13_LAUNCH_S_PARAMETERS.md)). A smooth copper track in EMerge needs Dk 4.76 for this. JLC states 4.4 for this prepreg.

The measured loss is 0.33–0.36 dB/cm. Smooth copper and a loss tangent of 0.02 give only 0.22.

## Why roughness slows the wave

The underside of the track is made rough on purpose, so that it holds on to the FR4. **Rq** is the RMS height of this roughness.

- **The magnetic field** goes deeper into rough copper, because the teeth conduct poorly. This adds inductance.
- **The electric field** stops at the tips of the teeth. The capacitance stays almost the same.

More inductance means a slower wave, just like a higher Dk. The current is also less evenly spread, so the loss grows.

The model is the gradient model from [T. Jaschke's thesis](https://tore.tuhh.de/dspace-cris-server/api/core/bitstreams/517e8711-5bf9-40df-b363-6c0c1fe0cc4b/content), equations 3.33–3.37: the conductivity rises smoothly from zero to solid copper across the rough layer.

EMerge has its own roughness setting, but it is an older formula that mainly adds loss. It raises the apparent Dk by only 0.01, so it can't show this effect.

## What was simulated

![Assumed cross-section of the track](assets/roughness/track_layers.png)

ENIG is nickel with a very thin gold layer. It covers the top and the sides of the track, **not the underside**. Nickel still matters, because about a quarter of the copper loss is in the top and sides, where the current crowds at the edges.

| Simulated track, Dk 4.5, at 5.8 GHz | $\varepsilon_\mathrm{eff}$ | Looks like Dk | Loss, dB/cm |
|---|---:|---:|---:|
| Smooth copper | 3.29 | 4.50 | 0.21 |
| Smooth copper and nickel | 3.32 | 4.54 | 0.25 |
| Rough copper | 3.40 | 4.67 | 0.26 |
| **Rough copper and nickel** | **3.45** | **4.75** | **0.30** |
| Measured | 3.46 | 4.76 | 0.33–0.36 |

**The close match is partly luck.** The roughness is assumed, and 2.8 µm is at the rough end for FR4 foil. With 2 µm the result would be lower.

## Assumed and typical values

| Parameter | Used | Typical |
|---|---:|---:|
| Dk of 7628 | 4.5 | JLC: 4.4; other makers 4.5–4.7 at 5–10 GHz |
| Loss tangent | 0.02 | about 0.015 |
| Rq, track underside | 2.8 µm | about 2 µm |
| Rq, top of L2 | 0.6 µm | 0.35–0.6 µm |
| Nickel thickness | 4 µm | 3–6 µm |
| Nickel conductivity | 1.5 × 10⁶ S/m | 1.1–1.8 × 10⁶ S/m |
| Gold | left out | about 0.05 µm |
| Track | 35 µm, rectangular | JLC: 41 µm, top 18 µm narrower |

The nickel is assumed to be non-magnetic. Usual ENIG nickel can be slightly magnetic, which would increase its effect.

The real Dk depends on the resin content. JLC states 49% resin; a 7628 with less resin has more glass and a higher Dk. So part of the 4.76 may well be real.

## Can we tell roughness from a higher Dk?

**Not from S-parameters alone.** The plot shows a calculated rough track and a smooth track with a slightly higher Dk and loss tangent. Both have nickel.

![A smooth track with higher Dk copies the rough track](assets/roughness/roughness_copy.png)

Over 0.1–6.3 GHz and 80 mm of track, they differ by less than **0.01 dB and 0.04°**. That is far too small for the NanoVNA. To separate them, we would have to know the real Dk to about 2% and the loss tangent to about 0.002.

| Idea | Result |
|---|---|
| Loss of the December lines, 5.3–6.3 GHz | Only a hint. Smooth copper needs a loss tangent of 0.030–0.033, rough copper 0.023–0.027. Typical is 0.015–0.02 |
| October sweeps, 10 MHz–6 GHz | Not usable. These are revision A boards, ordered with OSP, so without nickel. The 90 mm line also loses 0.11 dB at 10 MHz, where copper explains only 0.02 dB; the reason is unknown |
| New wideband sweep of revision B | Not enough alone, as shown above |
| Track impedance | Roughness makes it 2–2.5 Ω higher than a real higher Dk with the same delay. But 20 µm of board height changes it by about 2.7 Ω, and the height isn't known that well |
| Cut a coupon and look at the edge | Would work, but needs polishing and a microscope that resolves about 1 µm. **Skipped:** the underside roughness hardly changes the coupler's isolation |

## Does it also work for the coupler?

**Not for the isolation.** The measured comb coupler was simulated in both versions, on the same mesh, without a lid. On a plain track, both have the same delay: $\varepsilon_\mathrm{eff}$ 3.471 and 3.473.

| Comb coupler at 5.8 GHz, 50 Ω at all ports | Smooth, Dk 4.753 | Rough and nickel, Dk 4.5 |
|---|---:|---:|
| Coupling, S31 | −15.2 dB | −15.5 dB |
| Through, S21 | −0.48 dB | −0.61 dB |
| Isolation, S41 | −38.8 dB | −43.5 dB |
| Directivity | 23.6 dB | 28.0 dB |

The values are from the finest mesh. **Don't read them as exact:** at −40 dB, the isolation of one version moves by about 3 dB between meshes. The difference between the versions is reliable. As a complex number, S41 changes by 0.016 on all three meshes (187,000, 279,000 and 323,000 tetrahedra), within 4%.

**0.016 is not small.** It is 21 dB below the coupled signal. Depending on its phase, it can improve or spoil the directivity by several dB.

### Which part does it?

Starting from smooth copper with Dk 4.5, one change at a time (middle mesh):

| Change | Coupling | Phase of the even minus the odd mode |
|---|---:|---:|
| None | −15.0 dB | −0.5° |
| Rough underside and L2 | −15.1 dB | −0.5° |
| Nickel on top and sides | −15.3 dB | +0.3° |
| Both | −15.5 dB | +0.6° |
| Higher Dk, 4.753, instead | −15.2 dB | −1.3° |

In the **even mode**, both tracks carry the same voltage. In the **odd mode**, the voltages are opposite. A good directivity needs both modes to arrive with nearly the same phase.

- **Roughness** slows both modes equally, so the isolation hardly changes.
- **A higher Dk** slows the even mode more. The likely reason is that more of its field is in the FR4.
- **Nickel** slows the odd mode more. The likely reason is that its current flows on the side walls facing the gap, where the nickel is.

So a higher Dk and nickel push the coupler in opposite directions.

**This doesn't explain the poor measured directivity.** Both versions stay well above the measured 14–17 dB.

## What to do in the design

- **Single tracks and launches:** simulate with Dk 4.76–4.8 and smooth copper. The delay is then right.
- **Couplers:** put the nickel on the top and side walls into the model, and choose the Dk that gives the measured delay. This should be about 4.7. The underside roughness can be left out. This exact combination was not simulated yet.
- **Don't tune the coupler to one version.** A good design should keep its directivity with and without nickel.
- **Accept 2–2.5 Ω of uncertainty in the impedance.** It reflects about −32 dB, which is small next to one launch at about −15 dB.
- **Expect more loss than simulated:** about 0.35 instead of 0.22 dB/cm.
- **Ask JLC** for the resin content and the copper foil type, together with the Dk.

## How sure the numbers are

- With a finer mesh, nickel adds the same: 0.029 to $\varepsilon_\mathrm{eff}$ on smooth copper, and 0.048 instead of 0.052 on rough copper.
- A second pair of line lengths gives the same $\varepsilon_\mathrm{eff}$ for smooth copper.
- The wideband comparison uses a simple line formula adjusted to the EMerge results. It matches them within 1% in $\varepsilon_\mathrm{eff}$ and about 7% in loss.
- The width, height and thickness of the real track were not measured.
- In the model, the board height is counted from the tips of the rough copper, not from its average surface. For 2.8 µm these are 14 µm apart. This matters mostly for the impedance.
- The coupler was checked only at 5.8 GHz, and only the comb version. The half-wave coupler was not checked.

## Data and reproduction

Numbers: [metrics.json](assets/roughness/metrics.json) and [coupler_metrics.json](assets/roughness/coupler_metrics.json) (coupler). From `Frontend/emerge`:

```powershell
python -m coupon_10mm.roughness_line 2    # EMerge, all cases, 2 mm track
python -m coupon_10mm.roughness_line 5    # the same, 5 mm track
python -m coupon_10mm.report_roughness    # figures and numbers, no EM solve
python -m coupon_10mm.report_roughness_coupler    # coupler table, no EM solve
python -m unittest tests.test_roughness
```

The coupler is solved in EMerge 3, about 1–4 minutes and up to 16 GB of memory per case:

```powershell
.\.venv-emerge3\Scripts\python.exe -m half_wave.comb_roughness comb smooth4.753 rough4.5 --mesh-level comb_fine --frequencies 5.8
```

Half of the plain track is solved with second-order elements: 17,214 and 41,438 tetrahedra. The two lengths together give the track alone, without the ports.

Sources for the typical values:

- [JLCPCB impedance calculator guide](https://jlcpcb.com/help/article/user-guide-to-the-jlcpcb-impedance-calculator): Dk, resin content, copper shape. Read directly.
- [Isola Dk and loss tables](https://www.isola-group.com/wp-content/uploads/data-sheets/Product_Template___8211__Change_URL__Dk_Df_Tables.pdf), [Rogers copper foils](https://www.rogerscorp.com/-/media/project/rogerscorp/documents/advanced-electronics-solutions/english/properties---detailed-characteristics/copper-foils-for-high-frequency-circuit-materials.pdf), [IPC-4552](https://www.electronics.org/TOC/IPC-4552wAm-1-2.pdf) (nickel thickness), [AGC Nelco surface finishes](https://agc-nelco.com/vs-uploads/add-technical-articles/1453224385_Effects%20of%20Surface%20Finish%20on%20HF%20Signal%20Loss%20Using%20Various%20Substrate%20Materials%20Technical%20Article.pdf) (nickel resistivity). Values taken from search summaries, not checked in the documents.
- No datasheet with high-frequency values was found for JLC's exact material, Nan Ya NP-155F.
