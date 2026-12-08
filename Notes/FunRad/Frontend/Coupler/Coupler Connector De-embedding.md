---
title: Coupler — connector de-embedding
---

# Coupler — connector de-embedding

**Revision B, 5.3–6.3 GHz.** We tried to remove the SMA launches, the 25.8 mm feeds, the external loads and the VNA receiver match from the coupler measurements, using the 10/40/90 mm line coupons as a calibration kit. **The de-embedding does not settle the question.** All fixture variants fit the coupler data equally well, but they give intrinsic directivities from **9.7 to 24.6 dB at 5.8 GHz**. Coupling is robust at **−14.0 to −15.4 dB**, which agrees with the FEM.

The [measurement comparison](Coupler%20Measurement%20Comparison.md) and the [half-wave design note, section 8](Half-wave%20Coupler%20Design.md) describe the original discrepancy. This page tests the launch-mismatch explanation directly.

## 1. What is measured, and what is unknown

The LiteVNA files contain **forward transmission only** (S11, S21; the S12/S22 columns are zero placeholders). A full TRL calibration needs both directions, so we use a reduced model. Per frequency:

| Block | Model | Source |
|---|---|---|
| SMA launch, connector → pad centre | reciprocal two-port, e00, e11, t = e10² | fitted to line coupons |
| Track between pad centres | matched line, e^(−γℓ) | fitted to line coupons |
| VNA receiver | reflection Γr, uncorrected by the one-port calibration | fitted per session |
| External loads a/b/c | measured reflections (4 Nov) | `S11_load_*.s1p` |
| Coupler core | reciprocal, mirror-symmetric in both axes: S11, S21, S31, S41 | fitted to coupler files |

The pad-centre routes come from the board file: **14.8 / 44.8 / 94.8 mm** for the line coupons and **25.824 mm** for each coupler feed. All launches are assumed identical. The reference impedance is the track's characteristic impedance, as in a TRL calibration (explained in 2.1). Every frequency is solved independently, and the launch terms are smoothed over 50 MHz.

## 2. Launch extraction from the line coupons

![What is measured and what is removed](assets/deembedding/setup_diagram.png)

**What we are characterising, and what we remove:**

- **(a) Calibration structure.** The 10, 40 and 90 mm line coupons each carry the same SMA launch at both ends, with a plain microstrip track between them. The only difference between them is the track length, which is known from the board file. Comparing the three coupons separates what stays the same (the launch, orange) from what scales with length (the track, grey). This gives the launch error box E and the track's propagation constant γ. These coupons are measured only to learn E and γ; they are not the subject of the study.
- **(b) Device.** On the coupler coupon, every one of the four ports has the same SMA launch, followed by a 25.824 mm feed of the same track. The part we want is the blue coupler core between the two core planes. Everything between a VNA calibration plane and a core plane forms the port's fixture (launch E plus feed), and it is removed. Ports not connected to the VNA are closed with the external loads, which are also included in the model.
- **(c) Procedure.** We first fit E, γ and the receiver match Γr on (a). We then build each port's fixture from E and the feed length. Finally we fit the core to the coupler files in (b).

Sections 2.1 to 2.5 cover step 1, 2.6 covers step 2, and section 3 covers step 3.

### 2.1 Background: calibration, de-embedding and TRL

A VNA calibration puts the measurement reference plane at the end of the test cable. Everything beyond that plane belongs to the "device", including the SMA connector and its transition onto the microstrip. We call that transition the **launch**. To **de-embed** the launch, we describe it as a small two-port network (an *error box*), find its S-parameters, and remove it mathematically from the measurement.

**TRL (Thru–Reflect–Line)** is the standard way to find such error boxes on a PCB. Several test structures are built with the same launches:

- **Thru:** two launches back to back, or joined by a very short track.
- **Reflect:** a launch ending in a strongly reflecting termination, such as an open or a short. Its exact value does not need to be known.
- **Line:** two launches with a longer track between them. Only the approximate extra length is needed; the track's loss and phase velocity come out of the solution.

For TRL, the VNA measures all four S-parameters of every structure, in both directions. That is enough to solve the error boxes algebraically, with very few assumptions. The result is referenced to the characteristic impedance Zc of the track itself, not to 50 Ω. **Multiline TRL** uses several lines of different lengths so that, at every frequency, some pair has a usable length difference (see 2.5).

Our 10/40/90 mm line coupons are TRL-like line structures. However, the files contain only S11 and S21, and the VNA's receiving port is not corrected for its own mismatch. The TRL algebra therefore cannot be used. **Instead we built a physical model of one line coupon and fitted its unknowns to the measured data.** The price is the extra assumptions listed in 2.3.

### 2.2 Model of one line coupon

The signal path is: VNA port 1 → launch A → track of length ℓ → launch B (a mirror image of A) → VNA port 2 (the receiver).

**Launch.** Port 1 is the connector side and port 2 the track side:

$$
\mathbf{E}=\begin{pmatrix}e_{00} & e_{01}\\ e_{10} & e_{11}\end{pmatrix},\qquad e_{01}=e_{10}\ \text{(reciprocal)},\qquad t\equiv e_{10}e_{01}=e_{10}^{2}
$$

- $e_{00}$ is the reflection seen looking into the launch from the connector.
- $e_{11}$ is the reflection seen looking into the launch from the track.
- $t$ is the product of the forward and backward launch transmissions. Only $t$ appears in the equations, so the sign of $e_{10}$ never has to be chosen.

**Track.** The reference impedance is the track's own Zc, so the track has no reflections. It only delays and attenuates:

$$
x=e^{-\gamma\ell},\qquad \gamma=\alpha+j\beta,\qquad \beta=\frac{\omega\sqrt{\varepsilon_\text{eff}}}{c_0}
$$

ℓ is measured from pad centre to pad centre in the board file: 14.8, 44.8 and 94.8 mm.

**Receiver.** VNA port 2 reflects $\Gamma_r$. The one-port calibration on port 1 does not remove this.

![Every reflection and the coefficient used for it](assets/deembedding/reflections_diagram.png)

**Reading the figure.** Every face where a wave can partly bounce back has its own reflection coefficient, and each one belongs to the block it sits on:

- A two-port has **two** reflections, one per side. $S_{11}$ is for a wave arriving from the left, and $S_{22}$ for a wave arriving from the right. For a launch these are $e_{00}$ (connector side) and $e_{11}$ (track side).
- A load (a one-port) has **one** reflection, Γ. On the line coupon the final load is the VNA receiver, $\Gamma_r$. For the terminated S11 it is the external load, taken as Γ = 0.
- **VNA port 1 has no Γ.** It is the calibrated source. Its calibration removes its own mismatch, so a wave coming back to it is simply measured as $b_1$ and is not reflected again. That is why Γ appears only on the far side.

**The one identity used throughout.** A two-port S has a load connected to its port 2. At the port-2 plane, two different reflections face each other:

- $S_{22}$ belongs to the **two-port**. It is what you see looking back into the two-port from port 2, with port 1 matched. Only what is inside the two-port sets it.
- $\Gamma$ belongs to the **load**. It is what you see looking from port 2 out into whatever is connected. You can change it without touching the two-port.

The two are generally unrelated: a perfect two-port can sit on a bad load, and the reverse. A wave bounces back and forth between these two "mirrors". With this load, the input reflection is

$$
\Gamma_\text{in}=S_{11}+\frac{S_{12}S_{21}\,\Gamma}{1-S_{22}\Gamma}
$$

*Derivation.* Let $a_i$ be the waves going into the two-port and $b_i$ the waves coming out. Then $b_1=S_{11}a_1+S_{12}a_2$ and $b_2=S_{21}a_1+S_{22}a_2$. The load reflects $a_2=\Gamma b_2$. Substituting, $b_2=S_{21}a_1/(1-S_{22}\Gamma)$. Putting this back into $b_1$ gives $\Gamma_\text{in}=b_1/a_1$ as above.

The same result follows from counting paths. The direct reflection gives $S_{11}$. One trip through, reflected by the load and back gives $S_{21}\Gamma S_{12}$. Each extra round trip between the load and $S_{22}$ multiplies that by $S_{22}\Gamma$. The series $1+S_{22}\Gamma+(S_{22}\Gamma)^2+\dots$ sums to $1/(1-S_{22}\Gamma)$.

**(a) S11 with the far connector on a matched load** (`_terminated.s1p`). With nothing reflected back from the far connector, launch B seen from the track reflects $e_{11}$. Seen from launch A's track-side plane, that reflection has travelled the line twice: $\Gamma_L=x^2e_{11}$. Applying the identity to launch A:

$$
S_{11}^\text{term}=e_{00}+\frac{t\,x^2e_{11}}{1-e_{11}^2x^2}
$$

**(b) S21 into an ideal receiver.** The wave crosses launch A ($e_{10}$), the line ($x$) and launch B ($e_{10}$). Between the two track-side reflections it bounces, and each round trip multiplies it by $e_{11}x\cdot e_{11}x$:

$$
S_{21}^{0}=\frac{e_{10}\,x\,e_{10}}{1-e_{11}^2x^2}=\frac{t\,x}{1-e_{11}^2x^2}
$$

**(c) Adding the real receiver.** The coupon is a symmetric two-port, so $S_{22}=S_{11}^\text{term}$. With $\Gamma_r$ on port 2:

$$
S_{21}^\text{meas}=\frac{S_{21}^{0}}{1-S_{11}^\text{term}\Gamma_r}
$$

For the S11 recorded together with S21, launch B is now terminated by $\Gamma_r$ instead of a matched load. Seen from the track, it reflects $\Gamma_B=e_{11}+t\,\Gamma_r/(1-e_{00}\Gamma_r)$, again by the identity. Then

$$
S_{11}^\text{rx}=e_{00}+\frac{t\,x^2\,\Gamma_B}{1-e_{11}x^2\,\Gamma_B}
$$

**How the identity is chained for (c).** Work from the receiver back to port 1, collapsing one block at a time into a single "load" seen by the next block:

| Step | Two-port in the identity | Its $S_{11}$ / $S_{22}$ / $S_{12}S_{21}$ | Load Γ on its far side | Result |
|---|---|---|---|---|
| 1 | launch B, looked at from the track | $e_{11}$ / $e_{00}$ / $t$ | $\Gamma_r$ (receiver) | $\Gamma_B=e_{11}+\dfrac{t\,\Gamma_r}{1-e_{00}\Gamma_r}$ |
| 2 | track (matched, so only delay) | 0 / 0 / $x^2$ | $\Gamma_B$ | $\Gamma_L=x^2\,\Gamma_B$ |
| 3 | launch A, looked at from VNA port 1 | $e_{00}$ / $e_{11}$ / $t$ | $\Gamma_L$ | $S_{11}^\text{rx}=e_{00}+\dfrac{t\,\Gamma_L}{1-e_{11}\Gamma_L}$ |

In step 1, launch B is looked at from the track side, so its "$S_{11}$" is $e_{11}$ and its "$S_{22}$" is $e_{00}$: the mirror image of launch A. For (a), the receiver is replaced by an ideal load. Step 1 then gives just $\Gamma_B=e_{11}$.

Setting $\Gamma_r=0$ reduces (c) to (a) and (b). This is `line_model` in `reports/coupler_deembed.py`.

### 2.3 Unknowns, assumptions and solution

At each frequency there are **5 complex unknowns**: $e_{00}, e_{11}, t, \gamma, \Gamma_r$, which is 10 real numbers. Each line coupon provides **3 complex measurements**: $S_{11}^\text{rx}$, $S_{21}^\text{meas}$ and $S_{11}^\text{term}$, which is 6 real numbers. Compared with the unknowns:

- One line alone is under-determined.
- Two lines give 12 equations for 10 unknowns.
- Three lines give 18.

The model rests on these assumptions:

1. Both launches on a coupon are identical, and every coupon has the same launch.
2. The launch is reciprocal.
3. The track is uniform and equal to the reference impedance, so the launches are the only reflections.
4. The load in the terminated S11 measurement is ideal.
5. The one-port calibration fully corrects port 1, and $\Gamma_r$ is the same for every file in the session.

**Solution.** At each frequency, scipy `least_squares` minimises the real and imaginary parts of (model − measurement). Each frequency starts from the previous frequency's answer; the first starts from εeff = 3.4 and 0.35 dB/cm. γ is free at every frequency, so εeff and the loss are results of the fit, not inputs. Finally, each term is smoothed with a quadratic Savitzky–Golay filter over 51 points (50 MHz).

The **fit residual** quoted below is the rms of the real and imaginary misfits, in linear units. For comparison, trace noise is about 0.005.

### 2.4 Result

![Launch fit and hold-out check](assets/deembedding/launch_fit.png)

| At 5.8 GHz | Value |
|---|---:|
| Connector-side launch reflection e00 | −20 dB (range −22.6…−16.1 dB in band) |
| Track-side launch reflection e11 | −17 dB (range −18.2…−15.0 dB) |
| Track εeff / attenuation | 3.43 / 0.35 dB/cm |
| VNA receiver match, 1 Nov session | −12.9 dB |

**Launches reflect about −16 to −20 dB, as suspected in the earlier review.** The receiver match is poor too: the one-port calibration leaves it uncorrected.

**The extraction is not precise enough for isolation work:**
- With all three lines the fit residual is **0.025** (linear), against about 0.005 trace noise. The launches are not identical between coupons, or the model misses part of the setup.
- **Hold-out test:** fitting 10+90 mm and predicting the unused 40 mm coupon gives a median error of **0.43 dB in S21**, **2.0 dB in S11** with the receiver attached, and **5.7 dB in terminated S11**.
- The launch insertion loss oscillates by ±0.4 dB and goes negative in places. That ripple belongs to the VNA/cable setup, not to the launch.

### 2.5 Which line pair to trust

$e_{00}$ enters every line equation in the same way. $e_{11}$ enters only through $x^2e_{11}$, whose phase is turned by the round trip $2\beta\ell$. Two lines can therefore tell $e_{11}$ apart from $e_{00}$ and $\Gamma_r$ only through the difference in that rotation:

$$
\Delta\varphi = 2\beta\,\Delta\ell \pmod{360^\circ},\qquad \text{leverage}=\left|1-e^{j\Delta\varphi}\right| = 2\left|\sin\tfrac{\Delta\varphi}{2}\right|
$$

At Δφ ≈ 0° the two lines give the same equation, and $e_{11}$ is undetermined. Leverage is greatest (2) at 180°. With εeff = 3.43:

| Pair | Δℓ | Δφ at 5.725 / 5.8 / 5.875 GHz | Leverage at 5.8 GHz | Fit residual (median) | D at 5.8 GHz (section 3) |
|---|---:|---:|---:|---:|---:|
| 10 + 40 mm | 30 mm | 44° / 54° / 64° | 0.91 | 0.0111 | 9.7 |
| 40 + 90 mm | 50 mm | 193° / 210° / 227° | 1.93 | 0.0076 | 13.0 |
| 10 + 90 mm | 80 mm | 237° / 264° / 291° | 1.49 | **0.0033** | **14.7** |
| all three | | | | 0.0246 | 13.4 |

- **10 + 90 mm fits to within trace noise and has good leverage.** It is the most credible single launch estimate.
- **Every combination that includes the 40 mm coupon fits worse.** With all three lines, the residual is five times the noise. The 40 mm coupon does not agree with the other two: its launches differ (solder, connector seating, torque), or its measurement does. The nominal three-line fit spreads this disagreement over all the terms.
- **10 + 40 mm also has the weakest leverage** (Δφ ≈ 54°), so its $e_{11}$ is the least reliable. It gives the lowest D.
- A two-line fit has only two spare equations. It cannot check assumption 1, that launches are identical across coupons, so even the 10 + 90 result relies on it.

### 2.6 From line-coupon launch to coupler fixture

On the coupler coupon, each port has the same launch followed by a 25.824 mm feed (pad centre to the core's port plane, from the board file). The feed is treated as more of the same track, bends included. Each port's fixture is the launch plus the feed:

$$
x_f=e^{-\gamma\,\ell_\text{feed}},\qquad f_{11}=e_{00},\qquad f_{22}=e_{11}x_f^2,\qquad t_f=t\,x_f^2
$$

The four identical fixtures around the 4-port core give, by the matrix form of the identity in 2.2:

$$
\mathbf{S}_\text{meas}=\mathbf{F}_{11}+\sqrt{\mathbf{T}}\,\mathbf{S}_\text{core}\left(\mathbf{I}-\mathbf{F}_{22}\mathbf{S}_\text{core}\right)^{-1}\sqrt{\mathbf{T}}
$$

Here $\mathbf{F}_{11},\mathbf{F}_{22},\mathbf{T}$ are diagonal matrices holding the per-port fixture terms. Each measured file is then formed by terminating the unused ports in their measured loads and adding $\Gamma_r$ on the receiving port, as in 2.2 (c). Section 3 fits $\mathbf{S}_\text{core}$ to these files. The "core-side reflection phase ±60°" variants rotate $f_{22}$, which is the term section 2.5 shows to be the least well determined.

## 3. De-embedded horizontal core

![De-embedded core S-parameters](assets/deembedding/deembedded_core.png)

![Directivity after de-embedding](assets/deembedding/directivity.png)

Eleven horizontal files are used together (S11-only, S21, three S31 and six fully tightened S41). Their S11 columns are included. To expose the sensitivity, the same solve is repeated with eight fixture variants:

| Fixture variant | D at 5.8 GHz | D min / median, 5.725–5.875 GHz | S31 / S41 at 5.8 GHz | Core S11 at 5.8 GHz |
|---|---:|---:|---:|---:|
| Nominal: 10+40+90 mm lines | 13.4 | 11.4 / 13.3 | −15.05 / −28.5 | −18.7 |
| Lines 10+90 mm only | 14.7 | 11.8 / 14.1 | −15.34 / −30.0 | −19.6 |
| Lines 10+40 mm only | 9.7 | 6.9 / 8.8 | −14.02 / −23.8 | −11.6 |
| Lines 40+90 mm only | 13.0 | 11.4 / 12.4 | −14.65 / −27.7 | −18.9 |
| Launch reflections removed | 16.1 | 15.3 / 16.4 | −15.39 / −31.5 | −11.6 |
| Launch reflections ×1.5 | 10.4 | 8.7 / 10.2 | −15.09 / −25.5 | −19.8 |
| Core-side reflection phase +60° | 9.9 | 8.8 / 9.9 | −14.77 / −24.6 | −14.1 |
| Core-side reflection phase −60° | **24.6** | 19.2 / 22.9 | −15.16 / −39.8 | −15.6 |
| *Raw apparent, P2=a, P3/P4=c* | *18.5* | *15.2 / 18.5* | | |
| *FEM, εr 4.8* | *25.4* | *25.0 / 25.4* | *−15.44 / −40.9* | *≈ −40* |

**Every variant fits the coupler data with the same residual (0.0071, close to trace noise).** The coupler measurements therefore cannot tell which fixture is right. The answer comes from the fixture assumption, and the line coupons do not pin it down closely enough.

What the table does show:

1. **Coupling is robust.** Every variant gives −14.0…−15.4 dB at 5.8 GHz, around the FEM's −15.44 dB. The coupled-line gap and length are therefore close to the design.
2. **Directivity depends on the launch phase.** Rotating the core-side launch reflection by −60° moves D from 13 to **24.6 dB**, matching the εr 4.8 FEM. Launch reflections of the measured size, at a plausible phase, are enough to explain the gap. They are not proven to be the cause.
3. **Removing launch reflections altogether gives 16 dB.** Correcting only loads, receiver match and feed loss does not recover the FEM value.
4. **The core reflects much more than the FEM** in every variant: −11.6…−19.8 dB against about −40 dB. Either the launches on the coupler coupon differ from the line-coupon launches, or the as-built core and feeds are mismatched. These data cannot separate the two.

## 4. Can the exact FEM core reproduce the data?

![Launch reflection the FEM core would need](assets/deembedding/required_launch.png)

As an inverse test, the εr 4.8 FEM core is kept unchanged. Only the receiver match and a **separate, free track-side launch reflection on each port** are fitted:

| At 5.8 GHz | P1 | P2 | P3 | P4 |
|---|---:|---:|---:|---:|
| Launch reflection needed, dB | −6.3 | −10.8 | −16.2 | **+0.6** |

The line coupons give **−17 dB**. With line-coupon launches, the FEM core misses the data by a residual of **0.045**, against 0.007 for a fitted core. Explaining the measurements with the **exact** FEM core needs non-physical launches (|Γ| > 1 at P4) and much worse launches at P1/P2. Combined with section 3, the hardware core is probably not the FEM core. Part of the gap may still be launches, but at least the core reflection also differs.

## 5. Vertical coupon

The vertical coupler was measured on 6 December, with no line kit in that session. It is de-embedded with the November horizontal launches, nominal variant only:

| Load assumption | D at 5.8 GHz | D band min / median | S31 / S41 at 5.8 GHz | Fit residual |
|---|---:|---:|---:|---:|
| November load reflections | 10.1 | 9.4 / 10.1 | −14.25 / −24.4 | 0.024 |
| Ideal loads | 9.8 | 9.3 / 9.8 | −14.22 / −24.1 | 0.011 |

The result hardly depends on the loads. Ideal loads fit twice as well, which supports the earlier note that the December load letters may not be the November loads. **Vertical directivity stays about 10 dB after de-embedding, 3 dB below the horizontal nominal value.** The launch-phase sensitivity in section 3 applies here as well.

## 6. Verdict and what would settle it

**De-embedding confirms launches and receiver match of the right size to matter (−16…−20 dB and −13 dB), but it cannot separate launch error from the core.** Intrinsic directivity lies anywhere from about 10 to 25 dB, depending on a launch phase that the present line data do not fix. Coupling agrees with the FEM. Core reflection is consistently worse than the FEM, and the exact FEM core cannot reproduce the measurements with physical launches. The earlier conclusion that launch mismatch is the main explanation is therefore **plausible but not demonstrated**.

To make the de-embedding decisive:

1. **Measure both directions.** Reverse the coupon and record S22/S12 for the 10/40/90 mm lines and for each coupler path. This allows a real multiline TRL and removes the receiver-match unknown.
2. **Add a 2×-thru of the coupler feed** (2 × 25.824 mm, same bends and launch) on the next coupon. That fixture can be de-embedded directly, without assuming that launches on different coupons are identical.
3. **Enhanced-response or full two-port calibration** on the LiteVNA, so Γr no longer has to be fitted.

## Data and reproduction

From `Frontend/emerge`, with the project venv: `python -m reports.coupler_deembed`. The set-up and reflection figures come from `python -m reports.coupler_deembed_diagram`. No EM solve. All ten solves run in parallel and are cached in `results_deembed/`; the cache key includes the script and every input file hash. Sources and SHA-256 are listed in [metrics.json](assets/deembedding/metrics.json); de-embedded core samples are in [deembedded_core.npz](assets/deembedding/deembedded_core.npz).

Inputs: the horizontal line coupons (`coupon_revB_7628_horizontal_{10,40,90}mm_*`, 1 Nov), the [horizontal coupler files and loads](../Coupon/measurements/coupler_coupon_revB_7628_horizontal/) (4 Nov), the [vertical coupler files](../Coupon/measurements/coupler_coupon_revB_7628_vertical/) (6 Dec) and the [εr 4.8 FEM comb](assets/half_wave/comb_er4p8_wave_50ohm.s4p).
