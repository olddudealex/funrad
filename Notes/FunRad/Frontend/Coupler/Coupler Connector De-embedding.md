---
title: Coupler — connector de-embedding
---

# Coupler — connector de-embedding

**Revision B, 5.3–6.3 GHz.** We estimate the coupler core after removing launches, feeds and load/receiver reflections. **The answer depends strongly on the assumed launch:** eight models fit the same data equally well but give **9.7–24.6 dB directivity at 5.8 GHz**. This is a sensitivity range, not a measured uncertainty bound.

The [measurement comparison](Coupler%20Measurement%20Comparison.md) and the [half-wave design note, section 8](Half-wave%20Coupler%20Design.md) describe the original discrepancy. This page tests the launch-mismatch explanation directly.

## 1. What we remove

![Calibration structures, device and reference planes](assets/deembedding/setup_diagram.png)

1. **Fit the line coupons:** the 10/40/90 mm structures share a launch model; their different lengths reveal propagation and reflections.
2. **Build each coupler fixture:** one launch plus a 25.824 mm feed.
3. **Fit the core:** attach those fixtures, the external loads and the VNA receiver to a trial core; adjust the core until the calculated files match the measurements.

The saved files contain forward S11/S21; S12/S22 are zero placeholders. We therefore fit a model rather than perform a full TRL calibration. All quantities below are **complex phasors at one frequency**, not instantaneous voltages.

## 2. From travelling waves to the model

### 2.1 Blocks and assumptions

TRL uses common launches, through/line structures and a reflect standard to establish internal reference planes. Here we have line coupons but incomplete two-port measurements. The fit makes stronger assumptions:

| Assumption | Meaning here |
|---|---|
| Reciprocity | Each launch has equal forward/reverse transmission; its two reflections may differ. |
| Identical launches | The same launch model is used on both ends and on every coupon. |
| Coupon symmetry | Reversing the entire idealised line coupon leaves it unchanged; hence its S11 = S22. |
| Matched track | The internal reference is the track's $Z_c$; propagation has no reflection in that reference. |
| Calibration/load model | Port 1 is corrected; the external termination is ideal; receiver reflection is fitted per session. |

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

The external load is matched; the launches still reflect internally. This is the separately recorded `_terminated.s1p` measurement.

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

These are a second reflection loop, between the **whole coupon** and the receiver. Equivalently, work back from the receiver one block at a time:

$$
\Gamma_B=e_{11}+\frac{t\Gamma_r}{1-e_{00}\Gamma_r},\qquad
\Gamma_L=x^2\Gamma_B,\qquad
S_{11}^{\mathrm{rx}}=e_{00}+\frac{t\Gamma_L}{1-e_{11}\Gamma_L}.
$$

The code uses this last form; it is algebraically identical. Setting $\Gamma_r=0$ recovers (a) and (b).

### 2.3 Unknowns, assumptions and solution

At each frequency there are **5 complex unknowns**: $e_{00}, e_{11}, t, \gamma, \Gamma_r$, which is 10 real numbers. Each line coupon provides **3 complex measurements**: $S_{11}^\text{rx}$, $S_{21}^\text{meas}$ and $S_{11}^\text{term}$, which is 6 real numbers. Compared with the unknowns:

- One line alone is under-determined.
- Two lines give 12 equations for 10 unknowns.
- Three lines give 18.

More equations do not guarantee a unique or well-conditioned answer. The assumptions are listed in 2.1. In particular, load a was the LOAD calibration standard; its measured near-zero reflection is not independent proof of a 50 Ω match.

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

**The extraction is not precise enough for isolation work:**

- With all three lines the fit residual is **0.025** (linear), against about 0.005 trace noise. The launches are not identical between coupons, or the model misses part of the setup.
- **Hold-out test:** fitting 10+90 mm and predicting the unused 40 mm coupon gives a median error of **0.43 dB in S21**, **2.0 dB in S11** with the receiver attached, and **5.7 dB in terminated S11**.
- The fitted launch insertion loss ripples by ±0.4 dB and becomes negative in places. That is not physical launch gain; the unconstrained fit is absorbing setup/model errors.

### 2.5 Which line pair to trust

$e_{00}$ enters every line equation in the same way. $e_{11}$ enters only through $x^2e_{11}$, whose phase is turned by the round trip $2\beta\ell$. Two lines can therefore tell $e_{11}$ apart from $e_{00}$ and $\Gamma_r$ only through the difference in that rotation:

$$
\Delta\varphi = 2\beta\,\Delta\ell \pmod{360^\circ},\qquad \text{leverage}=\left|1-e^{j\Delta\varphi}\right| = 2\left|\sin\tfrac{\Delta\varphi}{2}\right|
$$

This is a phase-separation indicator, not the condition number of the full nonlinear fit. For lossless lines, Δφ ≈ 0° makes their round-trip factors coincide; attenuation and the other measurements also affect the actual fit. Leverage peaks at 180°. With εeff = 3.43:

| Pair | Δℓ | Δφ at 5.725 / 5.8 / 5.875 GHz | Leverage at 5.8 GHz | Fit residual (median) | D at 5.8 GHz (section 3) |
|---|---:|---:|---:|---:|---:|
| 10 + 40 mm | 30 mm | 44° / 54° / 64° | 0.91 | 0.0111 | 9.7 |
| 40 + 90 mm | 50 mm | 193° / 210° / 227° | 1.93 | 0.0076 | 13.0 |
| 10 + 90 mm | 80 mm | 237° / 264° / 291° | 1.49 | **0.0033** | **14.7** |
| all three | | | | 0.0246 | 13.4 |

- **10 + 90 mm** gives the smallest residual and useful phase separation in our band.
- Adding the **40 mm** coupon worsens the fit. Different launches or measurement errors could cause the disagreement.
- **10 + 40 mm** has the weakest phase separation at 5.8 GHz. A small residual alone does not establish a reliable launch estimate.

![Line-pair leverage and the eight fixture-dependent answers](assets/deembedding/conditioning_and_variants.png)

The left plot uses εeff = 3.43; shading marks 5.725–5.875 GHz. The right plot uses the saved fits: widely different D values have essentially the same coupler residual.

### 2.6 Four fixtures around the coupler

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

$\mathbf S_{\mathrm{out}}$ describes the **assembled four-port before attaching external loads**. It is not the incomplete S-matrix exported by the VNA. In the code, `sqrt(t)` constructs $\mathbf H$ from the per-fixture transmission product.

Read products from right to left. When the reflection series converges,

$$
\begin{aligned}
\mathbf S_{\mathrm{out}}={}&\underbrace{\mathbf F_{11}}_{\text{direct fixture reflection}}
+\underbrace{\mathbf H\mathbf S_c\mathbf H}_{\text{one visit to core}}\\
&+\underbrace{\mathbf H\mathbf S_c\mathbf F_{22}\mathbf S_c\mathbf H}_{\text{one return from fixtures}}+\cdots.
\end{aligned}
$$

The matrix order records the path and cannot be rearranged arbitrarily.

**Attach the loads.** Partition $\mathbf S_{\mathrm{out}}$ into retained ports $A$ and terminated ports $B$. Since $\mathbf a_B=\boldsymbol\Gamma_B\mathbf b_B$,

$$
\begin{aligned}
\mathbf b_B&=\mathbf S_{BA}\mathbf a_A+\mathbf S_{BB}\mathbf a_B,\\
\mathbf b_B&=\mathbf S_{BA}\mathbf a_A+\mathbf S_{BB}\boldsymbol\Gamma_B\mathbf b_B,\\
\mathbf b_B&=(\mathbf I-\mathbf S_{BB}\boldsymbol\Gamma_B)^{-1}\mathbf S_{BA}\mathbf a_A,\\
\mathbf b_A&=\mathbf S_{AA}\mathbf a_A+\mathbf S_{AB}\boldsymbol\Gamma_B\mathbf b_B,\\
\boxed{\mathbf S^{(A)}=\mathbf S_{AA}+\mathbf S_{AB}\boldsymbol\Gamma_B
(\mathbf I-\mathbf S_{BB}\boldsymbol\Gamma_B)^{-1}\mathbf S_{BA}.}
\end{aligned}
$$

For an S21/S31/S41 file, retain source and receiver and terminate the other two ports. Call the resulting two-port $R$. It need not be symmetric, so the receiver equations use its **own** $R_{22}$:

$$
y_{21}=\frac{R_{21}}{1-R_{22}\Gamma_r},\qquad
y_{11}=R_{11}+\frac{R_{12}R_{21}\Gamma_r}{1-R_{22}\Gamma_r}.
$$

Here port 2 of $R$ means the chosen receiver—physical coupler P2, P3 or P4. For an S11-only file, retain only the source and terminate the other three ports. This is `terminate` followed by `observe` in the script.

**Why fit instead of invert?** If the complete $\mathbf S_{\mathrm{out}}$ were known, define

$$
\mathbf X=\mathbf H^{-1}(\mathbf S_{\mathrm{out}}-\mathbf F_{11})\mathbf H^{-1}
=\mathbf S_c(\mathbf I-\mathbf F_{22}\mathbf S_c)^{-1}.
$$

Multiply on the right by $(\mathbf I-\mathbf F_{22}\mathbf S_c)$ and collect the core terms:

$$
\mathbf X-\mathbf X\mathbf F_{22}\mathbf S_c=\mathbf S_c,\qquad
(\mathbf I+\mathbf X\mathbf F_{22})\mathbf S_c=\mathbf X.
$$

This gives the core by a linear solve. Our files do not provide that complete matrix under matched terminations. Instead, the program varies a reciprocal, mirror-symmetric core and the session's receiver match:

$$
\mathbf S_c=\begin{pmatrix}
a&b&c&d\\b&a&d&c\\c&d&a&b\\d&c&b&a
\end{pmatrix},\qquad (a,b,c,d)=(S_{11},S_{21},S_{31},S_{41}).
$$

For each trial it repeats **fixtures → external loads → receiver**, then minimises the complex error against all recorded files. These symmetry constraints are assumptions about the core, not consequences of reciprocity alone.

**Algebra check:** synthetic tests compare these formulas with independent travelling-wave solves and recover a known core after embedding it in known fixtures. They pass to $10^{-13}$ absolute tolerance. This checks the implementation; it does not establish that the fixtures fitted to the real board are correct.

## 3. De-embedded horizontal core

![De-embedded core S-parameters](assets/deembedding/deembedded_core.png)

![Directivity after de-embedding](assets/deembedding/directivity.png)

Eleven files are fitted together, including their S11 columns. The **same measurements are reused** in eight extractions; both core and receiver match are refitted each time. The first four fixture models come from different line subsets. The last four are selected perturbations, not measured fixtures:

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

The shaded “range over 8 fixtures” in the directivity plot is simply the pointwise minimum/maximum of these eight answers. It is **not a confidence interval**, a rigorous bound, or a test of the equations. No passivity constraint was imposed on these fits.

Coupling changes relatively little (**−14.0…−15.4 dB**); isolation changes strongly. Rotating the assumed launch reflection by −60° raises the extracted D to **24.6 dB**, but this does not select that phase as correct. Removing launch reflections gives only **16 dB**. Fitted core S11 is **−11.6…−19.8 dB**, versus about −40 dB in the FEM, subject to the reference-impedance limitation in section 6.

## 4. Can the exact FEM core reproduce the data?

![Launch reflection the FEM core would need](assets/deembedding/required_launch.png)

As an inverse test, the εr 4.8 FEM core is kept unchanged. Only the receiver match and a **separate, free track-side launch reflection on each port** are fitted:

| At 5.8 GHz | P1 | P2 | P3 | P4 |
|---|---:|---:|---:|---:|
| Launch reflection needed, dB | −6.3 | −10.8 | −16.2 | **+0.6** |

The line coupons give **−17 dB**. With line-coupon launches, the fixed FEM core gives residual **0.045**, versus 0.007 for a fitted core. The free-reflection search gives |Γ| > 1 at P4: **that solution is nonphysical**. It does not prove that every physical fixture model would fail; other launch terms and feeds were held fixed, with the reference convention discussed below.

## 5. Vertical coupon

The vertical coupler was measured on 6 December, with no line kit in that session. It is de-embedded with the November horizontal launches, nominal variant only:

| Load assumption | D at 5.8 GHz | D band min / median | S31 / S41 at 5.8 GHz | Fit residual |
|---|---:|---:|---:|---:|
| November load reflections | 10.1 | 9.4 / 10.1 | −14.25 / −24.4 | 0.024 |
| Ideal loads | 9.8 | 9.3 / 9.8 | −14.22 / −24.1 | 0.011 |

Both load assumptions give about **10 dB D**, roughly 3 dB below the horizontal nominal extraction. Ideal loads fit better, but this does not identify the December loads. Both answers reuse the older horizontal launch model and retain its uncertainty.

## 6. Verdict and what would settle it

**The fitted launches and receiver can materially change isolation, but this extraction cannot assign the loss of directivity to one cause.** The eight assumptions give about 10–25 dB D; none is uniquely selected by the coupler data. Launch mismatch remains a plausible contributor.

**Reference impedance:** the fitted core uses the model track reference, while the FEM is renormalised to 50 Ω. The line fit does not measure $Z_c$. Their numerical comparison assumes those references are close; it is not an independent 50 Ω impedance measurement. The fitted S11 discrepancy and the failed fixed-core fit should be read with that limitation.

To make the de-embedding decisive:

1. **Record both directions under consistent calibration.** Reverse each line and coupler path to obtain S22/S12. A full multiline TRL also needs suitable through/reflect standards and an impedance-reference treatment; reversing the existing lines alone is not a complete TRL kit.
2. **Add a 2×-thru of the coupler feed** (2 × 25.824 mm, same bends and launch) on the next coupon. That fixture can be de-embedded directly, without assuming that launches on different coupons are identical.
3. **Enhanced-response or full two-port calibration** on the LiteVNA, so Γr no longer has to be fitted.

## Data and reproduction

From `Frontend/emerge`, with the project venv: `python -m reports.coupler_deembed`. The set-up figures come from `python -m reports.coupler_deembed_diagram`; wave-path, matrix and conditioning figures from `python -m reports.coupler_deembed_derivation`. Synthetic algebra checks: `python -m unittest tests.test_coupler_deembed_math`. No EM solve. All ten solves run in parallel and are cached in `results_deembed/`; the cache key includes the script and every input file hash. Sources and SHA-256 are listed in [metrics.json](assets/deembedding/metrics.json); de-embedded core samples are in [deembedded_core.npz](assets/deembedding/deembedded_core.npz).

Inputs: the horizontal line coupons (`coupon_revB_7628_horizontal_{10,40,90}mm_*`, 1 Nov), the [horizontal coupler files and loads](../Coupon/measurements/coupler_coupon_revB_7628_horizontal/) (4 Nov), the [vertical coupler files](../Coupon/measurements/coupler_coupon_revB_7628_vertical/) (6 Dec) and the [εr 4.8 FEM comb](assets/half_wave/comb_er4p8_wave_50ohm.s4p).
