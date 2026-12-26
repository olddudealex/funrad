---
title: Coupler — connector de-embedding
---
# Coupler — connector de-embedding

**The board shows 8–10 dB directivity at 5.8 GHz, against 21–22 dB for the simulated coupler. Most of the gap comes from the SMA launches.** With the launches removed, the coupler itself has about 14–17 dB.

- **Measured:** 8.4–9.8 dB straight from the files, on both boards and all four inputs.
- **Launches removed:** 14–17 dB, or 12–20 dB over all choices of line coupons.
- **Why the boards show less:** even a perfect 22 dB coupler would show only about 11 dB on them; see [section 3.5](#35-what-a-perfect-coupler-would-show-on-these-boards).
- **What changed on 2026-12-22:** S21 in the VNA files is 23.5 ps too long compared with S11. Before this was corrected, the coupler seemed to have only 9–10.5 dB; see [section 3.4](#34-the-s21-reference-plane).
- **Found on 2026-12-26:** the comb fingers on these boards are narrower than drawn, about 75 µm instead of 100 µm; see [section 3.6](#36-the-comb-fingers-are-too-narrow). In simulation, 75 µm fingers explain 66 % of the coupler's own extra leakage and 65 µm fingers 85 %; see [section 3.7](#37-what-the-thinner-fingers-do).
- **Confirmed by the Kapton test on 2026-12-26:** tape on either comb makes the leakage smaller, so the combs are too weak. 65 µm fingers fit this test best; see [section 3.8](#38-kapton-tape-test).
- **Conclusion:** with rough copper, nickel, 65–75 µm fingers and our launches, the simulation gives 9.6–10.4 dB, against 9.1 dB measured; see [section 3.9](#39-conclusion-simulation-against-measurement).
- **Next:** a new coupon with wider comb fingers and with resistors on the board; see [section 4](#4-plan).

Data: December session, 5.3–6.3 GHz. The launch itself is in [Coupon report 13](../Coupon/13_LAUNCH_S_PARAMETERS.md). All earlier results are in the [archived full version](Archive/Coupler%20De-embedding%20full%20version.md).

**Words used here**

| Term | Meaning |
|---|---|
| Launch | SMA connector, solder joint, pad and taper: everything between the cable and the plain track. |
| Core | The coupler alone, without launches and feed tracks. |
| Directivity D | Coupled signal minus isolated signal, in dB: $D=S_{31}-S_{41}$ when P1 is driven. |
| Raw ratio | The same difference taken directly from two VNA files. |
| Receiver | The VNA port that measures the output. It is not a perfect 50 Ω, so it reflects. |

## 1. What we remove

![Calibration structures, device and reference planes](assets/deembedding/setup_diagram.png)

1. **Fit the line coupons.** The 10/40/90 mm lines share one launch model. Their different lengths separate the launch from the track.
2. **Build each fixture.** One launch plus a 25.824 mm feed.
3. **Remove four fixtures** from the measured board. What is left is the core.

All quantities below are **complex amplitudes at one frequency**: they carry both size and phase.

## 2. From travelling waves to the model

### 2.1 Blocks and assumptions

The standard method for this job is TRL calibration (thru, reflect, line). It needs a reflect standard and both measurement directions at once. We have only lines and forward S11/S21 files, so we fit a model instead. The model assumes:

| Assumption | Meaning here |
|---|---|
| Reciprocity | Each launch has equal forward/reverse transmission; its two reflections may differ. |
| Identical launches | The same launch model is used on both ends and on every coupon. |
| Coupon symmetry | Reversing the entire idealised line coupon leaves it unchanged; hence its S11 = S22. |
| Matched track | The internal reference is the track's $Z_c$; propagation has no reflection in that reference. |
| S21 reference | Every S21 file is 23.5 ps too long compared with the S11 plane. This is removed before the fit; see [section 3.4](#34-the-s21-reference-plane). |
| Loads | Port 1 is corrected by the VNA calibration. Load A keeps its measured reflection (about −35 dB); the VNA receiver reflection is fitted. |

The two launches face opposite directions. Written with ports ordered **left to right**:

$$
E_A=\begin{pmatrix}e_{00}&h\\h&e_{11}\end{pmatrix},\qquad
E_B=\begin{pmatrix}e_{11}&h\\h&e_{00}\end{pmatrix},\qquad t=h^2.
$$

$e_{00}$ faces the connector; $e_{11}$ faces the track. $h$ is a one-way amplitude transmission. **$t$ is a product of complex transmissions, not transmitted power.** The code fits $t$ directly.

For track length $\ell$,

$$
x=e^{-\gamma\ell},\qquad \gamma=\alpha+j\beta,\qquad
\varepsilon_\mathrm{eff}=\left(\frac{c_0\beta}{\omega}\right)^2.
$$

The board's pad-centre routes are 14.8 / 44.8 / 94.8 mm. Their differences are 30 / 50 / 80 mm.

### 2.2 Line-coupon equations, step by step

**One terminated two-port.** Waves $a_i$ enter a block; $b_i$ leave it. A load reflects $a_2=\Gamma b_2$:

$$
\begin{aligned}
b_1&=S_{11}a_1+S_{12}a_2,\\
b_2&=S_{21}a_1+S_{22}a_2
     =S_{21}a_1+S_{22}\Gamma b_2,\\
b_2&=\frac{S_{21}a_1}{1-S_{22}\Gamma},\\
\Gamma_\mathrm{in}=\frac{b_1}{a_1}
&=S_{11}+\frac{S_{12}S_{21}\Gamma}{1-S_{22}\Gamma}.
\end{aligned}
$$

$S_{22}$ is the block's own reflection; $\Gamma$ is the reflection of whatever is connected to it. They face each other and form a reflection loop.

**(a) Reflection with an ideal external termination.** Launch B is terminated at its **connector**, so its track-side reflection is $\Gamma_B=e_{11}$. The wave must cross the track and return:

$$
1\ \xrightarrow{x}\ x\ \xrightarrow{e_{11}}\ xe_{11}
\ \xrightarrow{x}\ x^2e_{11},\qquad \Gamma_L=x^2e_{11}.
$$

Apply the preceding identity to **launch A**, with $S_{11}=e_{00}$, $S_{22}=e_{11}$, $S_{12}S_{21}=t$ and $\Gamma=\Gamma_L$:

$$
\boxed{S_{11}^{\mathrm{term}}
=e_{00}+\frac{t(x^2e_{11})}{1-e_{11}(x^2e_{11})}
=e_{00}+\frac{tx^2e_{11}}{1-e_{11}^2x^2}.}
$$

The external load is matched; the launches still reflect internally. This is the separately recorded `_termA.s1p` measurement. The code also includes the small reflection of load A.

**(b) Transmission into an ideal receiver.** Let $u$ be the total forward wave just after launch A. One internal round trip returns $qu$, where $q=e_{11}^2x^2$.

![Forward and returning waves at the pad-centre planes](assets/deembedding/wave_paths.png)

$$
\begin{aligned}
u&=ha_1+qu, & u&=\frac{ha_1}{1-q},\\
b_2&=hxu, &
\boxed{S_{21}^{0}=\frac{b_2}{a_1}=\frac{tx}{1-e_{11}^2x^2}.}
\end{aligned}
$$

The same denominator appears in S11 and S21 because both see the same internal loop. For $|q|<1$, counting paths gives the same answer:

$$
S_{21}^{0}=tx\,[1+q+q^2+\cdots].
$$

**(c) Replace the ideal receiver by the real VNA port.** The complete coupon has reflection $r=S_{11}^{\mathrm{term}}=S_{22}^{\mathrm{term}}$ and transmission $v=S_{21}^{0}=S_{12}^{0}$. Its receiver reflects $a_2=\Gamma_r b_2$:

$$
\begin{aligned}
b_2&=va_1+r\Gamma_r b_2,
&\boxed{S_{21}^{\mathrm{meas}}=\frac{b_2}{a_1}=\frac{v}{1-r\Gamma_r}},\\
b_1&=ra_1+v\Gamma_r b_2,
&\boxed{S_{11}^{\mathrm{rx}}=r+\frac{v^2\Gamma_r}{1-r\Gamma_r}}.
\end{aligned}
$$

These are a second reflection loop, between the **whole coupon** and the receiver. We can also calculate the input reflection by working from the receiver back towards launch A.

![Where the three equivalent reflection coefficients are defined](assets/deembedding/gamma_reference_planes.png)

Each $\Gamma$ is the returning-wave amplitude divided by the incident-wave amplitude **at its marked plane, looking into the circuit to the right**. Incident waves travel right; the diagram's arrows show the reflected waves returning left:

| Symbol | What lies to the right of that plane |
|---|---|
| $\Gamma_r$ | The receiver itself. |
| $\Gamma_B$ | Launch B plus the receiver, seen from the track. |
| $\Gamma_L$ | Track plus launch B plus receiver, seen by launch A. “L” means the equivalent **load on A**. |

They follow from the same terminated-two-port identity derived above:

$$
\Gamma_{\mathrm{in}}=S_{11}+\frac{S_{12}S_{21}\Gamma}{1-S_{22}\Gamma}.
$$

**1. Add launch B in front of the receiver.** Viewed from the track, B has $S_{11}=e_{11}$, $S_{22}=e_{00}$ and $S_{12}S_{21}=t$. Its load is $\Gamma_r$. Substitution gives

$$
\boxed{\Gamma_B=e_{11}+\frac{t\Gamma_r}{1-e_{00}\Gamma_r}.}
$$

**2. Add the track.** A wave crosses the track, reflects from $\Gamma_B$, then crosses back. Each crossing contributes $x$:

$$
\boxed{\Gamma_L=x\,\Gamma_B\,x=x^2\Gamma_B.}
$$

**3. Add launch A.** Now $S_{11}=e_{00}$, $S_{22}=e_{11}$, $S_{12}S_{21}=t$, and the load is $\Gamma_L$:

$$
\boxed{S_{11}^{\mathrm{rx}}=e_{00}+\frac{t\Gamma_L}{1-e_{11}\Gamma_L}.}
$$

Each step replaces everything to its right with one equivalent reflection coefficient, including repeated reflections. This is the form used by the code. Setting $\Gamma_r=0$ gives $\Gamma_B=e_{11}$ and $\Gamma_L=x^2e_{11}$, recovering (a); the transmission reduces to (b).

### 2.3 Unknowns, assumptions and solution

For each line length $\ell$, the fit uses these **three measurement equations**. The shorthand terms are

$$
x_\ell=e^{-\gamma\ell},\qquad
\Gamma_B=e_{11}+\frac{t\Gamma_r}{1-e_{00}\Gamma_r}.
$$

**External termination attached — S11:**

$$
\boxed{S_{11}^{\mathrm{term}}(\ell)
=e_{00}+\frac{t x_\ell^2 e_{11}}{1-e_{11}^2x_\ell^2}.}
$$

**VNA receiver attached — S11:**

$$
\boxed{S_{11}^{\mathrm{rx}}(\ell)
=e_{00}+\frac{t x_\ell^2\Gamma_B}{1-e_{11}x_\ell^2\Gamma_B}.}
$$

**VNA receiver attached — S21:**

$$
\boxed{S_{21}^{\mathrm{meas}}(\ell)
=\frac{t x_\ell}{(1-e_{11}^2x_\ell^2)
\left[1-S_{11}^{\mathrm{term}}(\ell)\Gamma_r\right]}.}
$$

On the right-hand side, $S_{11}^{\mathrm{term}}(\ell)$ is calculated from the first equation. $x_\ell$ and $\Gamma_B$ are also calculated terms, not additional unknowns. The same launch, propagation and receiver parameters are shared by all line lengths.

At each frequency there are **5 complex unknowns**: $e_{00}, e_{11}, t, \gamma, \Gamma_r$, which is 10 real numbers. Each line gives **3 complex measurements**, which is 6 real numbers. One line is not enough; two lines give 12 equations and three lines give 18. Every line was also measured in both directions, as a check on the assumption of identical launches.

**S21 correction.** $S_{21}^{\mathrm{meas}}$ is the file value multiplied by $e^{+j\omega\delta}$, with $\delta=23.5$ ps.

**Solution.** At each of 117 frequencies, a least-squares fit adjusts the unknowns until the calculated and measured complex values agree best. $\gamma$ is free, so the track loss and $\varepsilon_\mathrm{eff}$ are results, not inputs.

One file is left out: the terminated S11 of the 40 mm line (direct). It disagrees with all five other comparisons of the receiver with load A (0.50 against about 0.10), most likely a connection error.

### 2.4 Why the line length matters

A launch reflection that crosses the track and returns is rotated by $2\beta\ell$. Two lines separate the launch from the track only if this rotation differs between them:

$$
\Delta\varphi=2\beta(\ell_2-\ell_1),\qquad
L=\left|1-e^{-j\Delta\varphi}\right|=2\left|\sin\frac{\Delta\varphi}{2}\right|.
$$

$L$ is 0 when both lines look the same and 2 in the best case. At 5.8 GHz it is **0.9** for 10+40 mm, **1.5** for 10+90 mm and **1.9** for 40+90 mm. The shaded bands in section 3 show how the answer changes with this choice.

### 2.5 Four fixtures around the coupler

Each fixture is a launch followed by the 25.824 mm feed. With $x_f=e^{-\gamma\ell_f}$, its connector-side reflection, core-side reflection and one-way transmission are

$$
f_{11}=e_{00},\qquad f_{22}=e_{11}x_f^2,\qquad
h_f=hx_f,\qquad h_f^2=tx_f^2.
$$

The squared factor in $f_{22}$ is the trip from the core to the launch **and back**. Transmission $h_f$ crosses the feed once.

![Four fixtures and the wave directions used in the matrix equations](assets/deembedding/four_port_waves.png)

Collect the four port waves into vectors: $\mathbf a$ enters from the connectors, $\mathbf b$ leaves towards them, $\mathbf c$ enters the core and $\mathbf d$ leaves it. The fixture matrices are diagonal because there is no direct coupling between fixtures:

$$
\mathbf F_{11}=\operatorname{diag}(f_{11,1},\ldots,f_{11,4}),\quad
\mathbf F_{22}=\operatorname{diag}(f_{22,1},\ldots,f_{22,4}),\quad
\mathbf H=\operatorname{diag}(h_{f,1},\ldots,h_{f,4}).
$$

All matrices below are $4\times4$. The core matrix $\mathbf S_c$ is generally full. Write the same two-port wave equations at all four fixtures:

$$
\begin{aligned}
\mathbf b&=\mathbf F_{11}\mathbf a+\mathbf H\mathbf d,\\
\mathbf c&=\mathbf H\mathbf a+\mathbf F_{22}\mathbf d,\\
\mathbf d&=\mathbf S_c\mathbf c.
\end{aligned}
$$

Substitute the core equation into the second line, solve for $\mathbf c$, and then substitute into the first:

$$
\begin{aligned}
(\mathbf I-\mathbf F_{22}\mathbf S_c)\mathbf c&=\mathbf H\mathbf a,\\
\mathbf c&=(\mathbf I-\mathbf F_{22}\mathbf S_c)^{-1}\mathbf H\mathbf a,\\
\boxed{\mathbf S_{\mathrm{out}}=
\mathbf F_{11}+\mathbf H\mathbf S_c
(\mathbf I-\mathbf F_{22}\mathbf S_c)^{-1}\mathbf H.}
\end{aligned}
$$

$\mathbf S_{\mathrm{out}}$ describes the **assembled four-port before attaching external loads**. In the code, `sqrt(t)` constructs $\mathbf H$ from the per-fixture transmission product.

Read products from right to left. When the reflection series converges,

$$
\begin{aligned}
\mathbf S_{\mathrm{out}}={}&\underbrace{\mathbf F_{11}}_{\text{direct fixture reflection}}
+\underbrace{\mathbf H\mathbf S_c\mathbf H}_{\text{one visit to core}}\\
&+\underbrace{\mathbf H\mathbf S_c\mathbf F_{22}\mathbf S_c\mathbf H}_{\text{one return from fixtures}}+\cdots.
\end{aligned}
$$

The matrix order records the path and cannot be rearranged arbitrarily.

**Remove the fixtures.** Once $\mathbf S_{\mathrm{out}}$ is known, define

$$
\mathbf X=\mathbf H^{-1}(\mathbf S_{\mathrm{out}}-\mathbf F_{11})\mathbf H^{-1}
=\mathbf S_c(\mathbf I-\mathbf F_{22}\mathbf S_c)^{-1}.
$$

Multiply on the right by $(\mathbf I-\mathbf F_{22}\mathbf S_c)$ and collect the core terms:

$$
\mathbf X-\mathbf X\mathbf F_{22}\mathbf S_c=\mathbf S_c,\qquad
\boxed{\mathbf S_c=(\mathbf I+\mathbf X\mathbf F_{22})^{-1}\mathbf X.}
$$

### 2.6 Loads and receiver

The files do not contain $\mathbf S_{\mathrm{out}}$ directly, because the other three ports are never perfectly matched. Why this matters: with P1 driven, the main unwanted signals at P4 are

$$
\widetilde S_{41}\approx S_{41}+S_{42}\Gamma_2S_{21}+S_{43}\Gamma_3S_{31}.
$$

$\Gamma_2$ and $\Gamma_3$ are the reflections of whatever closes P2 and P3. Most of the power goes to P2, so a small reflection there comes back through the coupler and lands on P4. It can hide the real leakage or add to it.

**Exact form.** Drive port $p$ with a unit wave. The diagonal matrix $\mathbf G$ holds the reflections of load A, load B and the receiver at their ports, and zero at the driven port:

$$
\mathbf a=\mathbf e_p+\mathbf G\mathbf b,\qquad \mathbf b=\mathbf S_{\mathrm{out}}\mathbf a
\qquad\Rightarrow\qquad
\boxed{\mathbf a=(\mathbf I-\mathbf G\mathbf S_{\mathrm{out}})^{-1}\mathbf e_p.}
$$

The file then contains $b_p$ (its S11) and $b_\mathrm{RX}$ (its S21). Sixteen files per board, with every port pair in both directions, are fitted together. The unknowns are $\mathbf S_{\mathrm{out}}$, load B and the receiver. Load A keeps its measured value, because an error shared by all loads cannot be separated from the launches.

Fitting load B instead of using its separate bench measurement reduces the median misfit from 0.015 to 0.008 on the horizontal board and from 0.012 to 0.003 on the vertical one.

## 3. Results

### 3.1 Directivity

![Directivity: raw files, launches removed, and simulation](assets/deembedding/couplers_2026_12_13/result_directivity.png)

| Directivity at 5.8 GHz, dB | Horizontal board | Vertical board |
|---|---:|---:|
| Raw ratio, four inputs | 8.8–9.8 | 8.4–9.3 |
| Loads and receiver corrected, launches still included | 8.4–9.2 | 7.6–8.4 |
| **Core: launches and feeds removed** | **14.2–16.8** | **14.8–15.9** |
| Core, all choices of line coupons | 12.4–20.4 | 13.0–19.9 |
| Core, with $e_{11}$ from EMerge | 16.4–20.1 | 17.6–18.9 |
| *Core before the S21 correction* | *8.9–10.5* | *9.3–10.3* |
| *Simulated core, no lid: EMerge / openEMS* | *22.2 / 20.6* | *22.2 / 20.6* |

The two boards agree, so this is not one bad connection. The dotted curves use the same measured data and change only $e_{11}$. Grey shading marks 5.725–5.875 GHz. The coloured bands show the spread between inputs and line choices; they are not statistical error bars.

### 3.2 Core S-parameters

This section uses the measured launch, with S21 corrected.

![Core S-parameters, input P1](assets/deembedding/couplers_2026_12_13/result_core.png)

| At 5.8 GHz, input P1, dB | S11 | S21 | S31 | S41 |
|---|---:|---:|---:|---:|
| Horizontal board | −23.7 | −0.7 | −15.9 | −30.2 |
| Vertical board | −29.4 | −0.8 | −15.4 | −30.7 |
| *EMerge, no lid* | *−39.2* | *−0.4* | *−15.1* | *−37.3* |
| *openEMS, no lid* | *−32.9* | *−0.4* | *−16.2* | *−36.7* |

**Coupling is right; isolation is about 7 dB too weak.** S31 is within 1 dB of simulation. S21 now stays below −0.2 dB everywhere. Before the correction it rose to +0.3 dB, which a passive coupler cannot do. This supports the correction, because it was not used to find it.

### 3.3 Where the leakage comes from

![Leakage split into a constant part and an echo](assets/deembedding/couplers_2026_12_13/result_leakage.png)

Divide the isolated signal by the coupled one. Leakage made inside the short coupler hardly changes over 1 GHz. An echo from a launch or load travels along the feeds and back, so its phase rotates quickly. This allows a fit of

$$
\frac{S_{41}}{S_{31}}=\underbrace{r_0}_{\text{constant: coupler}}+\underbrace{r_1\,S_{21}\,e^{-j2\pi(f-f_0)\tau}}_{\text{echo: launches and loads}}.
$$

- **Constant part:** 0.17–0.20 on all eight inputs (0.14–0.22 for other echo delays that fit almost as well). Alone it would give **14–15.5 dB**. EMerge predicts 0.08.
- **Echo part:** 0.17–0.25, which alone would give 12–15 dB.
- The two add near 5.8 GHz and give the measured 9–10 dB.

This split uses only the raw ratio, so the S21 correction does not affect it. Its constant part, 14–15.5 dB, agrees with the corrected core.

If this constant part is real, it has the same sign as the leakage of the coupler **without** combs (0.43 in simulation), so the combs would be working too weakly. The photos in [section 3.6](#36-the-comb-fingers-are-too-narrow) point the same way.

### 3.4 The S21 reference plane

The launch reflection $e_{11}$ used to have the wrong phase: 67° measured against 20° simulated. The cause is in the VNA files. **S21 is 23.5 ps longer than the S11 plane allows:**

![Reference planes in EMerge and in the VNA files](../Coupon/assets/launch/reference_planes.png)

The fit cannot see such an offset by itself, because it hides it in the launch. Instead of $t$ and $e_{11}$ it returns

$$
t\,e^{-j\omega\delta}\quad\text{and}\quad e_{11}\,e^{+j\omega\delta}.
$$

Their product is unchanged, so S11 still fits. The offset shows up in energy conservation: the measured launch broke it by about 100°. [Coupon report 13](../Coupon/13_LAUNCH_S_PARAMETERS.md#reference-planes) shows how both planes were found.

The result depends on this correction, so here it is for several values:

| S21 correction | $e_{11}$ at 5.8 GHz | Energy conservation error | D, horizontal | D, vertical | Variation of the ratio, H / V |
|---:|---:|---:|---:|---:|---:|
| none | −14.2 dB, 67° | 100° | 8.9–10.5 dB | 9.3–10.3 dB | 0.109 / 0.129 |
| 20 ps | −14.6 dB, 34° | 19° | 13.1–15.5 dB | 13.9–14.9 dB | 0.058 / 0.048 |
| **23.5 ps** | **−14.7 dB, 28°** | **5°** | **14.2–16.8 dB** | **14.8–15.9 dB** | **0.058 / 0.040** |
| 27 ps | −14.8 dB, 22° | −9° | 15.2–18.0 dB | 15.6–16.8 dB | 0.064 / 0.038 |
| *EMerge launch* | *−13.8 dB, 20°* | *within 3°* | | | |

The last column is the spread of $S_{41}/S_{31}$ over 5.3–6.3 GHz. For a short coupler it should be small. It was not used to choose the correction, and the correction still makes it 2–3 times smaller.

**What we can say:** the coupler alone has about **13–18 dB** for corrections of 20–27 ps. That is better than the 9–10 dB at the connectors, but still 4–9 dB below simulation. The cause of the offset is not checked on the VNA yet; see step 1 of the plan.

### 3.5 What a perfect coupler would show on these boards

This is the reverse calculation. Take the simulated 22 dB core, put our launches, feeds and loads around it, and calculate the directivity that the VNA would show at 5.8 GHz:

| Launch reflection $e_{11}$ | With perfect 50 Ω loads | With our fitted loads and receiver |
|---|---:|---:|
| None | 22.0–22.2 dB | 16.5–17.3 dB |
| EMerge (0.20, 20°) | 9.0 dB | 9.8–10.0 dB |
| **Measured (0.18, 28°)** | **9.9–10.0 dB** | **11.0–11.2 dB** |
| *Our boards, raw files* | | *8.4–9.8 dB* |

- **Even a perfect coupler would show only about 11 dB on these boards.** Ours show 8.4–9.8 dB. Most of the gap to 22 dB therefore comes from the launches.
- The remaining 1–3 dB fit a coupler that is somewhat weaker than designed: 14–17 dB instead of 22 dB.
- **Better loads alone cannot fix this**, because the launch sits in front of the load. It reflects about 0.18, load B 0.10–0.11 and the receiver 0.09–0.11.

For the next launch: with $|e_{11}|=0.1$ (−20 dB) and perfect loads, the boards would show at least 13 dB for any phase, and with 0.05 (−26 dB) at least 16 dB. Even a good SMA launch therefore limits this measurement.

### 3.6 The comb fingers are too narrow

All couplers measured here are revision B, made with ENIG. The combs were checked under a microscope only on revision A, made with OSP. The coupler copper is identical in both ordered Gerber files, so the boards should look the same. They do not:

![Both combs of both revisions with the drawn outline, and the finger widths](assets/comb_photos/comb_photos.png)

*Phone RAW photos, taken one after the other with the same camera settings, distance and light. Blue line: the drawing. The left combs are turned by 180°, so that all look the same way.*

| Average of 2 combs × 2 photos, µm | Rev A | Rev B | Difference | Range of the difference |
|---|---:|---:|---:|---:|
| **Finger, bright width** | 82 | 62 | **−22** | −26 to −15 |
| **Slot between fingers** | 118 | 137 | **+20** | +14 to +26 |
| Coupled track | 323 | 322 | −2 | −16 to +17 |
| Gap between the coupled tracks | 176 | 178 | +2 | −19 to +16 |

The widths are for green light and the edge at half brightness. The last two columns also include blue light and two other definitions of the edge.

**Use the difference, not the bright width.** The copper edges look dark in this light, so everything appears too narrow, on revision A as well. The microscope gives the real size of revision A: fingers 95 µm, slots 104 µm, tracks 372 µm. Subtracting the difference gives revision B.

![Revision A under the microscope, with a scale in mm](assets/comb_photos/microscope_rev_a.png)

*Revision A (OSP) under the microscope, 13 October 2026; scale in mm. The values in the photo are measured by hand and rounded. The table uses averages over all fingers of the left comb.*


| | Drawn | Rev A, microscope | **Rev B, estimate** |
|---|---:|---:|---:|
| Finger width | 100 µm | 95 µm | **about 75 µm (65–85)** |
| Slot between fingers | 100 µm | 104 µm | **about 125 µm (115–135)** |
| Coupled track | 370 µm | 372 µm | no clear change, at most about 15 µm narrower |

- **The end fingers are the thinnest.** In revision B, finger 1 is 5–12 µm thinner than fingers 2–5 in both combs, and finger 6 of the left comb is about 20 µm thinner. In revision A all fingers are nearly equal.
- **The tracks lost less than the fingers.** This holds for every definition of the edge. But "no change" is not proven: one photo pixel is about 12 µm, and the result moves with the definition, so the tracks may have lost up to about 15 µm. Only the coupled tracks were measured, not the feed lines.
- **The combs get weaker.** Wider slots mean less capacitance between the fingers. This is the direction that [section 3.3](#33-where-the-leakage-comes-from) suggested from the measurements.
- **The bottom of the copper is not visible.** If its sides slope, the fingers are wider at the bottom than on top, and the effect is smaller.

**The cause is open.**

- **Simple over-etching does not fit well.** It removes about the same amount from every copper edge, so the tracks should also be about 22 µm narrower.
- **Something seems to affect narrow copper more.** One possibility is the printing of the pattern before etching, because 100 µm lines are close to the limit of the process. This is a guess; the photos do not show it.
- **ENIG itself is probably not the cause.** The copper is etched before the finish is applied, and ENIG then *adds* a few µm of nickel on each side.

**To settle it:** photograph revision B with the same USB microscope, magnification and light as revision A: one photo with the fingers and both coupled tracks, one of a feed line.

[Section 3.7](#37-what-the-thinner-fingers-do) shows what this does to the coupler.

Method: each comb is aligned to the drawing, and the scale comes from the finger and track spacing, which etching does not change. On artificial photos with known sizes, a 70 µm finger reads 72 µm and a 100 µm finger 100 µm. The numbers are in [comb_photos.json](assets/comb_photos/comb_photos.json).

### 3.7 What the thinner fingers do

The photos allow 65–85 µm and do not show the bottom of the copper, so three finger shapes were simulated. Each finger loses the same amount at its tip as at each side. The tracks stay as drawn.

![Two of the simulated finger shapes against the drawing](assets/deembedding/couplers_2026_12_13/etched_shapes.png)

| Coupler alone, 5.8 GHz | Coupling | Isolation | Directivity | D read from the files (board H / V) |
|---|---:|---:|---:|---:|
| Fingers as drawn, 100 µm | −15.5 dB | −43.5 dB | 28.0 dB | 12.5 / 12.8 dB |
| Sloping sides, 75 µm top, 100 µm bottom | −15.5 dB | −45.9 dB | 30.4 dB | 12.1 / 12.3 dB |
| **75 µm all the way down** | −15.2 dB | −34.8 dB | **19.6 dB** | **10.3 / 10.4 dB** |
| **65 µm all the way down** | −15.1 dB | −32.1 dB | **17.0 dB** | **9.5 / 9.6 dB** |
| *Measured core, input P1 (board H / V)* | *−15.9 / −15.4 dB* | *−30.2 / −30.7 dB* | *14.3 / 15.3 dB* | *9.2 / 9.0 dB* |

The drawn coupler has 28 dB here and 22 dB in section 3.1, because this model includes rough copper and nickel ([Coupon report 14](../Coupon/14_ROUGHNESS_AND_NICKEL.md)).

![Leakage of the coupler alone: simulation and measurement](assets/deembedding/couplers_2026_12_13/etched_combs.png)

*Each point is the isolated signal divided by the coupled one. The distance from zero gives the directivity.*

- **Thinner fingers move the leakage towards the measured values.** 75 µm fingers cover 66 % of the way from the drawn coupler to the measured ones, 65 µm fingers 85 %. In the files, 65 µm gives 9.5 dB, against the measured 9.1 dB.
- **The bottom of the finger decides.** With sloping sides the change is about five times smaller, and the coupler even gets slightly better, because it passes through its best point. This shape alone would not explain the measurement.
- **The small rest is within the errors.** The 23.5 ps correction alone moves the measured coupler between 13 and 18 dB.
- **It does not replace the launch problem.** In the files, the thinner fingers cost only 2–3 dB, because the launches hide the coupler.

**For the next coupon:** losing 12.5 µm per edge costs this design 8 dB. The combs need wider fingers and slots, so that the same etching error matters less.

The three meshes agree: the change of S41 is 0.023, 0.021 and 0.022 for 75 µm, and 0.030, 0.029 and 0.028 for 65 µm. The table uses the finest one, and the medium one for the last column.

### 3.8 Kapton tape test

Tape adds capacitance between the fingers, so it makes a comb stronger. If the combs are too weak, one taped comb must make the leakage **smaller**. Measured on the horizontal board on 2026-12-26: VNA on P1 and P4, loads on P2 and P3, 5.3–6.3 GHz. Only one comb was taped at a time, and every state was saved twice.

![S41 with and without tape, and the size of the change](assets/deembedding/couplers_2026_12_13/tape_measured.png)

*Left: S41 as a point; the distance from zero is its size. The 23.5 ps correction is applied. Right: the change stays clear over the whole band.*

| 5.725–5.875 GHz | S41 | Change of S41, size | Change of S41, angle |
|---|---:|---:|---:|
| No tape | −27.2 dB | | |
| **Side 2 taped** | **−29.5 dB** | **0.014** | **−86°** |
| Tape removed | −27.1 dB | 0.0003 | |
| **Side 1 taped** | **−28.6 dB** | **0.009** | **−85°** |

**The data is reliable.** Without tape, S41 is within 0.001 of the December file, and it came back after the tape was removed.

**Result: the combs are too weak.** Either taped comb reduces the leakage, in the direction that the model predicts. The model gives this for one taped comb:

| Fingers in the model | Change of S41, slots with air | Change of S41, slots filled with glue | S41 in the file: no tape → air / glue |
|---|---:|---:|---:|
| 100 µm, as drawn | 0.016 at −90° | 0.028 at −93° | −30.4 → −31.5 / −30.3 dB |
| 75 µm, straight | 0.012 at −87° | 0.021 at −89° | −27.8 → −29.8 / −30.8 dB |
| **65 µm, straight** | **0.011 at −85°** | **0.019 at −87°** | **−27.0 → −28.7 / −29.8 dB** |
| *Measured* | *side 1: 0.009 at −85°* | *side 2: 0.014 at −86°* | *−27.2 → −28.6 / −29.5 dB* |

- **65 µm fingers fit best of the three.** They give the right S41 before the tape, and nearly the right one after it. The leakage in [section 3.7](#37-what-the-thinner-fingers-do) also fits 65 µm better.
- **The size of the change alone cannot decide between 65 and 75 µm.** It depends more on how well the glue fills the slots. Side 1 is close to the value for air in the slots, side 2 lies between air and glue.
- **The prediction made before the test was two to three times too large**, because it assumed drawn fingers and filled slots.
- **The two sides differ**, probably because the tape did not stick equally well. For an ideal coupler, both combs give the same effect on S41.
- **The coupler itself improves.** Scaling the model to the measured change gives about 17–18 dB with side 1 taped and 20–21 dB with side 2 taped, instead of 14.3 dB. This is an estimate, not a direct measurement.

**Limits:** the vertical board and both combs together were not measured. The Dk of the tape (3.1) is assumed, so the test alone cannot give the finger width. S31 was not measured with tape; the model changes it by less than 0.3 dB.

### 3.9 Conclusion: simulation against measurement

This puts all findings together: rough copper and nickel ([Coupon report 14](../Coupon/14_ROUGHNESS_AND_NICKEL.md)), the thinner fingers, and the measured launches and loads.

![Simulated and measured S31 and S41, with and without the launches](assets/deembedding/couplers_2026_12_13/conclusion.png)

*Input P1. Left: the simulated coupler with the measured launches and loads of the horizontal board around it, against the VNA files. Right: the coupler alone. Grey area: 5.725–5.875 GHz.*

| Simulated coupler | Through loss, alone | D, alone, 5.8 GHz | D in the files | Error of S41 in the files |
|---|---:|---:|---:|---:|
| As drawn, smooth copper | 0.48 dB | 30 dB | 11.8 dB | 2.0 dB |
| + rough copper and nickel | **0.61 dB** | 27 dB | 12.6 dB | 3.6 dB |
| **+ 75 µm fingers** | 0.62 dB | 20 dB | **10.4 dB** | **1.0 dB** |
| **+ 65 µm fingers** | 0.62 dB | 17 dB | **9.6 dB** | **1.2 dB** |
| *Measured* | *0.57–0.77 dB* | *14–17 dB* | *9.1 dB* | |

*Loss: average over 5.3–6.3 GHz. D in the files: average over 5.725–5.875 GHz, both boards and all four inputs. Error: typical (rms) difference in dB over 5.3–6.3 GHz. All rows use the medium mesh.*

- **Roughness and nickel explain the loss, not the directivity.** They raise the through loss to the measured level. On their own they make S41 fit worse, because they shift the balance of the coupler the other way.
- **The thin fingers explain the extra leakage.** They reduce the error of S41 from 3.6 dB to about 1 dB, and change the loss and S31 very little.
- **The launches explain most of the low reading.** They turn a coupler of 17–20 dB into 9.6–10.4 dB in the files.
- **65 or 75 µm?** Near 5.8 GHz 65 µm fits better, over the whole range both fit equally well. So the fingers are about 65–75 µm wide.

**How far to trust this:** the finger width was taken from the photos and compared at 5.8 GHz; the rest of the frequency range was not used to choose it. The launches come from the line coupons, but load B and the VNA receiver were fitted from the same coupler files, so the left plot is not fully independent. This matters: with the separate bench value of load B, the 65 µm coupler would show 7.3 dB instead of 9.6 dB. But that value does not fit our files: the misfit is 2–3 times larger on the horizontal board and 4–7 times on the vertical one, while both boards give nearly the same fitted load. Only the size of S41 is compared here; its phase is typically off by 7–19°. The ripple in the right plot is most likely left over from removing the launches, because such a short coupler should change smoothly.

## 4. Plan

### Step 1. Repeat the measurement with better loads

Not needed for the present boards, because the launches limit them. Keep the new loads for the next coupon.

1. Use matched RF loads from one family and measure the S11 of each. This also checks load A, which was the calibration standard and so has no independent check.
2. Put a **6–10 dB attenuator on VNA port 2** and include it in the calibration. New loads do not improve the receiver itself.
3. **Sweep 0.5–6.3 GHz.** A wide sweep separates coupler leakage from launch echoes far better than 1 GHz can.
4. **Calibrate with the same adapters that you measure with**, and enter the length of the calibration parts in the VNA software. Then save one S2P file of the through itself. It must show the real delay of the through, not zero. This checks the 23.5 ps correction.
5. Repeat the terminated 40 mm line. If a proper two-port VNA is available, use it.

Expect cleaner data, not a much higher directivity.

### Step 2. Kapton tape on the combs: done

The combs are too weak, as expected from the photos. See [section 3.8](#38-kapton-tape-test).

### Step 3. Ask JLC about the substrate

εr = 4.8 is not a direct measurement. It is the value that makes the model match the measured delay, assuming 0.2104 mm height and 0.37 mm track width. The 2-D, EMerge and openEMS line models all support about 4.8; the most accurate EMerge line gives 4.76. Different line pairs give roughly **4.6–4.9**. Dense 7628 glass, copper roughness, nickel, or a different real height or width could each raise it. [Coupon report 14](../Coupon/14_ROUGHNESS_AND_NICKEL.md) shows that roughness and nickel could explain most of it, and why the measurements can't separate them from a real higher Dk. In the coupler itself, a higher Dk doesn't replace the nickel: the isolation changes.

Ask for the laminate maker and type, resin content, copper foil type, Dk with its **test frequency and method**, pressed thickness, and finished track width. Ask also why the 0.10 mm comb fingers of revision B came out at about 0.075 mm, and send a photo. A cross-section of one coupon would answer the geometry part directly.

### Step 4. New coupon

P2 and P3 disturb the isolated port about equally. Make **two copies of each coupler**, with 50 Ω resistors on the board in place of the unused connectors:

| Copy | Connectors | Resistors on the board |
|---|---|---|
| Isolation | P1, P4 | P2, P3 |
| Coupling | P1, P3 | P2, P4 |

- **The resistor must be good too.** A via inductance of 0.3 nH alone reflects about 0.11 at 5.8 GHz, as much as load B. Use small RF resistors with several ground vias.
- **Add a test line** ending in the same resistor, so that its reflection is known.
- **Add a short and an open at the pad centre.** They confirm the phase of $e_{11}$ directly.
- **Add ground vias along the tracks**, and improve the launch.
- **Fingers and slots wider than 0.10 mm.** JLC's minimum is [0.09 mm](https://jlcpcb.com/6-layer-pcb), so the present fingers are close to the limit, and a normal etching error is a large part of their width.
- **Coupler variants:** the current design, two steps of stronger combs, and no combs. Simulate them with the finger width that JLC really makes. For scale: one taped comb (side 2) cancelled about half of the leakage at input P1.

The Kapton test is done, so the coupon no longer has to wait for it.

## Data and reproduction

Raw files: [Kapton test](../Coupon/measurements/coupler_coupon_revB_7628_horizontal_kapton/) and [December session](../Coupon/measurements/2026-12-13-remeasurements/), the latter named `board_number_INsource_RXreceiver_Aport_Bport.s2p`. Results: [core_extraction.json](assets/deembedding/couplers_2026_12_13/core_extraction.json) (with file hashes) and `core_extraction.npz`.

From `Frontend/emerge` with the project venv:

```powershell
python -m reports.coupler_core            # fits: S21 offset, launch, boards, core, launch limit
python -m reports.coupler_core_figures    # the three plots of section 3
python -m coupon_10mm.report_launch       # launch plots and S11 plane, needed by the next line
python -m reports.coupler_deembed_diagram # the theory diagrams and the reference planes
python -m reports.coupler_comb_photos     # finger widths from the photos, section 3.6
python -m reports.coupler_etched          # over-etched fingers against the measurement, section 3.7
python -m reports.coupler_tape            # tape prediction made before the test
python -m reports.coupler_tape_figure     # its plot
python -m reports.coupler_tape_measured   # the measured tape test, section 3.8
python -m reports.coupler_conclusion      # simulation against measurement, section 3.9
python -m unittest tests.test_coupler_core tests.test_coupler_new_session tests.test_coupler_tape
```

The tape runs themselves need EMerge 3 and 10–16 GB of memory: `.venv-emerge3\Scripts\python.exe -m half_wave.comb_tape none left left_bridged` (add `--fingers straight` for 75 µm or `--fingers straight65` for 65 µm). The etched fingers: `-m half_wave.comb_etched straight sloped straight65`. The other frequencies for section 3.9: `-m half_wave.comb_sweep`. The summary is in [tape_prediction.json](assets/deembedding/couplers_2026_12_13/tape_prediction.json).

No script writes into this note. See also the [simulation cross-check](OpenEMS%20Coupler%20Cross-check.md) and the [half-wave design](Half-wave%20Coupler%20Design.md).
