---
title: Coupler — connector de-embedding
---

# Coupler — connector de-embedding

**The board gives about 9–10 dB directivity at 5.8 GHz, against 21–22 dB for the simulated coupler.** How much of the gap belongs to the coupler itself is still open, because the answer depends on the launch used in the correction.

- **Measured:** 8.4–9.8 dB straight from the files, on both boards and all four inputs.
- **Measured launch removed:** 9–10.5 dB, or 8–12 dB over all choices of line coupons.
- **Same data, but with the launch reflection from EMerge:** 16–20 dB, close to simulation.
- **The difference between the two** is mostly a 47° phase difference in one number, $e_{11}$, the launch reflection seen from the track.
- **Next:** measure $e_{11}$ better, and test the comb teeth; see [section 4](#4-what-to-do-next).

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
| Loads and receiver corrected, launches still included | 9.1–10.0 | 8.5–9.3 |
| **Core: launches and feeds removed** | **8.9–10.5** | **9.3–10.3** |
| Core, all choices of line coupons | 8.1–11.7 | 8.5–11.3 |
| **Core, with $e_{11}$ from EMerge** | **16.3–20.3** | **18.0–19.5** |
| *Simulated core, no lid: EMerge / openEMS* | *22.2 / 20.6* | *22.2 / 20.6* |

The two boards agree, so this is not one bad connection. The dotted curves use the same measured data and change only $e_{11}$. Grey shading marks 5.725–5.875 GHz. The coloured bands show the spread between inputs and line choices; they are not statistical error bars.

### 3.2 Core S-parameters

This section uses the measured launch.

![Core S-parameters, input P1](assets/deembedding/couplers_2026_12_13/result_core.png)

| At 5.8 GHz, input P1, dB | S11 | S21 | S31 | S41 |
|---|---:|---:|---:|---:|
| Horizontal board | −23.3 | −1.1 | −15.8 | −25.0 |
| Vertical board | −29.8 | −1.2 | −15.3 | −25.3 |
| *EMerge, no lid* | *−39.2* | *−0.4* | *−15.1* | *−37.3* |
| *openEMS, no lid* | *−32.9* | *−0.4* | *−16.2* | *−36.7* |

**Coupling is right; isolation is uncertain.** S31 is within 1 dB of simulation. With the measured launch, S41 is 11–12 dB too high. The ripple of S21, which even rises above 0 dB, is not real: it shows the remaining error of the launch model.

### 3.3 Where the leakage comes from

![Leakage split into a constant part and an echo](assets/deembedding/couplers_2026_12_13/result_leakage.png)

Divide the isolated signal by the coupled one. Leakage made inside the short coupler hardly changes over 1 GHz. An echo from a launch or load travels along the feeds and back, so its phase rotates quickly. This allows a fit of

$$
\frac{S_{41}}{S_{31}}=\underbrace{r_0}_{\text{constant: coupler}}+\underbrace{r_1\,S_{21}\,e^{-j2\pi(f-f_0)\tau}}_{\text{echo: launches and loads}}.
$$

- **Constant part:** 0.17–0.20 on all eight inputs (0.14–0.22 for other echo delays that fit almost as well). Alone it would give **14–15.5 dB**. EMerge predicts 0.08.
- **Echo part:** 0.17–0.25, which alone would give 12–15 dB.
- The two add near 5.8 GHz and give the measured 9–10 dB.

If this constant part is real, it has the same sign as the leakage of the coupler **without** combs (0.43 in simulation), so the combs would be working too weakly.

### 3.4 How much the launch phase matters

The launch reflection $e_{11}$ has nearly the same size in measurement and EMerge (0.20 in both), but its phase is 67° measured and 20° simulated. [Coupon report 13](../Coupon/13_LAUNCH_S_PARAMETERS.md) shows both. The table keeps the EMerge size and rotates its phase step by step towards the measured value:

| $e_{11}$ used in the correction | D at 5.8 GHz, horizontal | vertical | Variation of the ratio, H / V |
|---|---:|---:|---:|
| EMerge | 16.3–20.3 | 18.0–19.5 | 0.087 / 0.071 |
| EMerge + 20° | 12.1–14.5 | 13.1–14.2 | 0.046 / 0.051 |
| EMerge + 30° | 10.7–12.7 | 11.4–12.4 | 0.046 / 0.064 |
| EMerge + 50° | 8.5–10.1 | 8.9–9.9 | 0.082 / 0.106 |
| Measured | 8.9–10.5 | 9.3–10.3 | 0.109 / 0.129 |

The last column is the spread of $S_{41}/S_{31}$ over 5.3–6.3 GHz. For a short coupler it should be small, so a small value suggests a better launch. It favours a phase **between** the two, which gives about 11–15 dB. This is a hint, not a proof.

**What we can say:** the 9–10 dB at the connectors is certain. The coupler alone is somewhere between **9 and 20 dB**. The present data cannot tell a weak coupler from a wrong $e_{11}$.

## 4. What to do next

1. **Sweep the existing boards over 0.5–6.3 GHz.** A wider sweep separates coupler leakage from launch echoes far better than 1 GHz can. No new hardware is needed.
2. **Repeat two measurements:** the terminated 40 mm line, and loads A and B with the same calibration as the coupler.
3. **Cover only the comb teeth** with Kapton tape and repeat S31 and S41. This strengthens the combs; a clear change in directivity shows how well they are tuned.
4. **Photograph the combs** under a microscope. Over-etched teeth and gaps weaken the compensation.
5. **On the next coupon:** 50 Ω terminations on the board at P2 and P3, which avoid the launches there; a short or open at the pad centre, which gives the phase of $e_{11}$ directly; ground vias along the tracks; and a better launch. Change the combs only after this.

## Data and reproduction

Raw files: [December session](../Coupon/measurements/2026-12-13-remeasurements/), named `board_number_INsource_RXreceiver_Aport_Bport.s2p`. Results: [core_extraction.json](assets/deembedding/couplers_2026_12_13/core_extraction.json) (with file hashes) and `core_extraction.npz`.

From `Frontend/emerge` with the project venv:

```powershell
python -m reports.coupler_core            # fits: launch, boards, core, phase test
python -m reports.coupler_core_figures    # the three plots of section 3
python -m reports.coupler_deembed_diagram # the theory diagrams
python -m unittest tests.test_coupler_core tests.test_coupler_new_session
```

No script writes into this note. See also the [simulation cross-check](OpenEMS%20Coupler%20Cross-check.md) and the [half-wave design](Half-wave%20Coupler%20Design.md).
