---
title: Coupler — connector de-embedding
---

# Coupler — connector de-embedding

> **Archived 19 December 2026.** Full version, with the November results and every intermediate check. The current short note is [[Coupler Connector De-embedding]]. Some numbers here are superseded: the launch fit still includes one faulty 40 mm file, and load B uses its bench value.


**Revision B, 5.3–6.3 GHz.** The [new December session](#8-new-horizontal-and-vertical-couplers--december-session) gives roughly **10–11 dB connector-plane directivity** after load/receiver correction. The [coupler-only estimate](#85-coupler-only-estimate-with-a-shared-launch-model), using a common launch fitted to all three lines, gives **9.3 dB for H / 9.8 dB for V at P1, 5.8 GHz**. This extraction assumes identical launches; its small fitted gain and line-subset spread are shown explicitly. Sections 1–6 retain the earlier study.

The [measurement comparison](Coupler%20Measurement%20Comparison.md) and the [half-wave design note, section 8](Half-wave%20Coupler%20Design%20full%20version.md) describe the original discrepancy. This page tests the launch-mismatch explanation directly.

## 1. What we remove

![Calibration structures, device and reference planes](../assets/deembedding/setup_diagram.png)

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

![Forward and returning waves at the pad-centre planes](../assets/deembedding/wave_paths.png)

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

![Where the three equivalent reflection coefficients are defined](../assets/deembedding/gamma_reference_planes.png)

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

At each frequency there are **5 complex unknowns**: $e_{00}, e_{11}, t, \gamma, \Gamma_r$, which is 10 real numbers. Each line coupon provides **3 complex measurements**: $S_{11}^\text{rx}$, $S_{21}^\text{meas}$ and $S_{11}^\text{term}$, which is 6 real numbers. Compared with the unknowns:

- One line alone is under-determined.
- Two lines give 12 equations for 10 unknowns.
- Three lines give 18.

More equations do not guarantee a unique or well-conditioned answer. The assumptions are listed in 2.1. In particular, load a was the LOAD calibration standard; its measured near-zero reflection is not independent proof of a 50 Ω match.

**Solution.** At each frequency, scipy `least_squares` minimises the real and imaginary parts of (model − measurement). Each frequency starts from the previous frequency's answer; the first starts from εeff = 3.4 and 0.35 dB/cm. γ is free at every frequency, so εeff and the loss are results of the fit, not inputs. Finally, each term is smoothed with a quadratic Savitzky–Golay filter over 51 points (50 MHz).

The **fit residual** quoted below is the rms of the real and imaginary misfits, in linear units. For comparison, trace noise is about 0.005.

### 2.4 Result

![Launch fit and hold-out check](../assets/deembedding/launch_fit.png)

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

Changing line length changes the phase of a round-trip reflection. To compare just these rotations, define the **unit-magnitude phase factors**

$$
p_i=e^{-j2\beta\ell_i},\qquad |p_i|=1.
$$

These are not complete signal amplitudes. A wave travelling to B and back is instead

$$
u_{\mathrm{return},i}=u_{\mathrm{out}}\,e_{11}\,e^{-2\alpha\ell_i}\,p_i.
$$

The phase factors exclude the starting amplitude, reflection coefficient and attenuation. Their difference measures phase separation. With $\Delta\varphi=2\beta(\ell_2-\ell_1)$,

$$
\begin{aligned}
p_1-p_2&=p_1\left(1-e^{-j\Delta\varphi}\right),\\
L\equiv|p_1-p_2|&=\left|1-e^{-j\Delta\varphi}\right|
=\left|1-e^{j\Delta\varphi}\right|
=2\left|\sin\frac{\Delta\varphi}{2}\right|.
\end{aligned}
$$

The **1** comes from factoring out the first line's phase; $|p_1|=1$, so that common rotation does not change the distance. We call $L$ **leverage**: 0 means equal phase; 2 means opposite phase.

This is a phase-separation indicator, not the condition number of the full nonlinear fit. For lossless lines, Δφ ≈ 0° makes their round-trip factors coincide; attenuation and the other measurements also affect the actual fit. Leverage peaks at 180°. With εeff = 3.43:

| Pair | Δℓ | Δφ at 5.725 / 5.8 / 5.875 GHz | Leverage at 5.8 GHz | Fit residual (median) | Horizontal coupler D at 5.8 GHz |
|---|---:|---:|---:|---:|---:|
| 10 + 40 mm | 30 mm | 44° / 54° / 64° | 0.91 | 0.0111 | 9.7 |
| 40 + 90 mm | 50 mm | 193° / 210° / 227° | 1.93 | 0.0076 | 13.0 |
| 10 + 90 mm | 80 mm | 237° / 264° / 291° | 1.49 | **0.0033** | **14.7** |
| all three | | | | 0.0246 | 13.4 |

Here **D is the horizontal coupler's directivity after de-embedding with each line pair's fitted launch model**: $D=S_{31}(\mathrm{dB})-S_{41}(\mathrm{dB})$. It is not a property of the line pair. Section 3 gives the horizontal results; section 5 treats the vertical coupler separately.

- **10 + 90 mm** gives the smallest residual and useful phase separation in our band.
- Adding the **40 mm** coupon worsens the fit. Different launches or measurement errors could cause the disagreement.
- **10 + 40 mm** has the weakest phase separation at 5.8 GHz. A small residual alone does not establish a reliable launch estimate.

![Line-pair leverage and the four measured-line extraction results](../assets/deembedding/conditioning_and_variants.png)

The left plot uses εeff = 3.43; shading marks 5.725–5.875 GHz. The right plot shows **horizontal-coupler D at 5.8 GHz**. Its shared **0.0071 data-fit RMS** measures agreement with the recorded complex S-parameters, not an error bar on D.

### 2.6 Four fixtures around the coupler

Each fixture is a launch followed by the 25.824 mm feed. With $x_f=e^{-\gamma\ell_f}$, its connector-side reflection, core-side reflection and one-way transmission are

$$
f_{11}=e_{00},\qquad f_{22}=e_{11}x_f^2,\qquad
h_f=hx_f,\qquad h_f^2=tx_f^2.
$$

The squared factor in $f_{22}$ is the trip from the core to the launch **and back**. Transmission $h_f$ crosses the feed once.

![Four fixtures and the wave directions used in the matrix equations](../assets/deembedding/four_port_waves.png)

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

**Unconstrained fits.** Some fitted networks imply power gain. A passive PCB cannot generate power, so those fits cannot be accepted as physical models.

![De-embedded core S-parameters: four measured-line launch fits only](../assets/deembedding/deembedded_core_measured_lines.png)

![Directivity after de-embedding: four measured-line launch fits only](../assets/deembedding/directivity_measured_lines.png)

The shaded bands above contain **only the four launch fits based on measured line subsets**: 10+40+90, 10+90, 10+40 and 40+90 mm. At each frequency the band spans their minimum and maximum. The solid blue curve is the nominal three-line fit; EMerge and vertical curves are separate references, outside the band.

Eleven horizontal files are fitted together, including their S11 columns. The same coupler files and external-load assignments are used for every extraction; the core and receiver match are refitted each time.

### External loads included in the fit

![Indicated S11 of the three RF loads on the same axes](../assets/deembedding/load_s11.png)

Each file uses the measured **complex** reflection of its named loads. This plot shows their magnitudes; shading marks 5.725–5.875 GHz. Load a was the LOAD calibration standard, so its low indicated S11 does not independently establish its absolute match. Load b differs substantially from a/c.

![All three loads on a zoomed 50 Ω Smith chart](../assets/deembedding/load_smith.png)

The Smith chart shows the same complex reflections, zoomed around the 50 Ω centre; stars mark 5.8 GHz. The grid resistance values are normalised to 50 Ω. The calibration-load caveat also applies here.

| Horizontal measurement | External loads on unused ports | Files, including repeats |
|---|---|---:|
| S11 | P2=a, P3=b, P4=c | 1 |
| S21 | P3=b, P4=c | 1 |
| S31 | P2=a, P4=c | 2 |
| S31 | P2=a, P4=b | 1 |
| S41 | P2=a, P3=b | 2 |
| S41 | P2=c, P3=b | 1 |
| S41 | P2=a, P3=c, fully tightened | 3 |

### Four extractions from measured line coupons

Only the line-coupon subset used to estimate the launch changes:

| Fixture variant | D at 5.8 GHz | D min / median, 5.725–5.875 GHz | S31 / S41 at 5.8 GHz | Core S11 at 5.8 GHz |
|---|---:|---:|---:|---:|
| Nominal: 10+40+90 mm lines | 13.4 | 11.4 / 13.3 | −15.05 / −28.5 | −18.7 |
| Lines 10+90 mm only | 14.7 | 11.8 / 14.1 | −15.34 / −30.0 | −19.6 |
| Lines 10+40 mm only | 9.7 | 6.9 / 8.8 | −14.02 / −23.8 | −11.6 |
| Lines 40+90 mm only | 13.0 | 11.4 / 12.4 | −14.65 / −27.7 | −18.9 |
| *Raw apparent, P2=a, P3/P4=c* | *18.5* | *15.2 / 18.5* | | |
| *EMerge, εr 4.8* | *25.4* | *25.0 / 25.4* | *−15.44 / −40.9* | *≈ −40* |

The four-fit band is **not a confidence interval**, a rigorous bound, or a test of the equations. No passivity constraint was imposed on these fits.

Across these four fits, coupling is **−14.0…−15.4 dB**, while D is **9.7–14.7 dB** at 5.8 GHz. Fitted core S11 is **−11.6…−19.6 dB**, versus about −40 dB in the EMerge, subject to the reference-impedance limitation in section 6.

## 4. Can the exact EMerge core reproduce the data?

![Launch reflection the EMerge core would need](../assets/deembedding/required_launch.png)

As an inverse test, the εr 4.8 EMerge core is kept unchanged. Only the receiver match and a **separate, free track-side launch reflection on each port** are fitted:

| At 5.8 GHz | P1 | P2 | P3 | P4 |
|---|---:|---:|---:|---:|
| Launch reflection needed, dB | −6.3 | −10.8 | −16.2 | **+0.6** |

The line coupons give **−17 dB**. With line-coupon launches, the fixed EMerge core gives residual **0.045**, versus 0.007 for a fitted core. The free-reflection search gives |Γ| > 1 at P4: **that solution is nonphysical**. It does not prove that every physical fixture model would fail; other launch terms and feeds were held fixed, with the reference convention discussed below.

## 5. Earlier vertical coupler data — excluded

The user reported incorrect load-code assignments in the old vertical coupler files. Their de-embedded results are excluded. Section 8 assesses both couplers from the new session.

## 6. Verdict and what would settle it

**The four measured-line launch fits give about 10–15 dB D at 5.8 GHz.** These are unconstrained estimates; some imply power gain and cannot establish the intrinsic directivity of the hardware. This extraction cannot assign the loss of directivity to one cause; launch mismatch remains a plausible contributor.

**Reference impedance:** the fitted core uses the model track reference, while the EMerge is renormalised to 50 Ω. The line fit does not measure $Z_c$. Their numerical comparison assumes those references are close; it is not an independent 50 Ω impedance measurement. The fitted S11 discrepancy and the failed fixed-core fit should be read with that limitation.

To make the de-embedding decisive:

1. **Record both directions under consistent calibration.** Reverse each line and coupler path to obtain S22/S12. A full multiline TRL also needs suitable through/reflect standards and an impedance-reference treatment; reversing the existing lines alone is not a complete TRL kit.
2. **Add a 2×-thru of the coupler feed** (2 × 25.824 mm, same bends and launch) on the next coupon. That fixture can be de-embedded directly, without assuming that launches on different coupons are identical.
3. **Enhanced-response or full two-port calibration** on the LiteVNA, so Γr no longer has to be fitted.

## 7. New line measurements — December session

This separate chapter uses the new `2026-12-13-remeasurements` files: **both directions of H 10/40/90 mm and V 90 mm**, plus new loads A/B. Each direction includes S11/S21 with the VNA receiver and a separate S11 with external load A. All sweeps have **1001 points over 5.3–6.3 GHz**. Direct/reverse refer to the physical line orientation; zero S12/S22 export columns are not reverse measurements.

![New line transmission and externally terminated reflection](../assets/deembedding/remeasurements_2026_12_13/lines.png)

| Line | S21 at 5.8 GHz, direct / reverse, dB | S11 with A at 5.8 GHz, direct / reverse, dB |
|---|---:|---:|
| H 10 mm | [-0.51](../../Coupon/measurements/2026-12-13-remeasurements/H_Line10mm_direct.s2p) / [-0.50](../../Coupon/measurements/2026-12-13-remeasurements/H_Line10mm_reverse.s2p) | [-21.09](../../Coupon/measurements/2026-12-13-remeasurements/H_Line10mm_direct_termA.s1p) / [-22.50](../../Coupon/measurements/2026-12-13-remeasurements/H_Line10mm_reverse_termA.s1p) |
| H 40 mm | [-1.69](../../Coupon/measurements/2026-12-13-remeasurements/H_Line40mm_direct.s2p) / [-1.67](../../Coupon/measurements/2026-12-13-remeasurements/H_Line40mm_reverse.s2p) | [-17.98](../../Coupon/measurements/2026-12-13-remeasurements/H_Line40mm_direct_termA.s1p) / [-19.16](../../Coupon/measurements/2026-12-13-remeasurements/H_Line40mm_reverse_termA.s1p) |
| H 90 mm | [-3.60](../../Coupon/measurements/2026-12-13-remeasurements/H_Line90mm_direct.s2p) / [-3.68](../../Coupon/measurements/2026-12-13-remeasurements/H_Line90mm_reverse.s2p) | [-16.65](../../Coupon/measurements/2026-12-13-remeasurements/H_Line90mm_direct_termA.s1p) / [-15.19](../../Coupon/measurements/2026-12-13-remeasurements/H_Line90mm_reverse_termA.s1p) |
| V 90 mm | [-3.72](../../Coupon/measurements/2026-12-13-remeasurements/V_Line90mm_direct.s2p) / [-3.77](../../Coupon/measurements/2026-12-13-remeasurements/V_Line90mm_reverse.s2p) | [-15.74](../../Coupon/measurements/2026-12-13-remeasurements/V_Line90mm_direct_termA.s1p) / [-14.16](../../Coupon/measurements/2026-12-13-remeasurements/V_Line90mm_reverse_termA.s1p) |

S21 agrees closely between directions. H and V 90 mm also have similar transmission. S11 differs between ends and changes when the receiver is replaced by A; the new files preserve both conditions for the next extraction.

![S11 with the VNA receiver versus external load A](../assets/deembedding/remeasurements_2026_12_13/receiver_vs_loadA.png)

![New differential propagation estimates compared with November](../assets/deembedding/remeasurements_2026_12_13/propagation.png)

Using the same [differential-line calculation](../../Coupon/12_LINE_PARAMETERS_AND_MASK.md), the 40/10 and 90/10 mm pairs give **εeff ≈ 3.51 / 3.45** and **0.39 / 0.39 dB/cm attenuation** at 5.8 GHz, averaged over the two directions. Dotted curves are the November measurements. The extra lengths are 30 and 80 mm; the established phase branches use one and three full turns respectively. These are line-ratio estimates, without launch/receiver de-embedding.

![New load A/B magnitudes and Smith chart](../assets/deembedding/remeasurements_2026_12_13/loads.png)

The new loads indicate **-34.9 dB S11 for A** and **-20.9 dB for B** at 5.8 GHz. These new letters are not mapped to the older a/b/c. There were **two calibration setups**: the main line/coupler calibration used **part of A**, while the load-measurement calibration used **complete A** as the LOAD standard. Both complete loads were then measured. Thus A's low indicated S11 mainly checks reconnection; B is measured under the assumption that complete A is ideal. Neither result independently establishes A's absolute match. The exact main-calibration subassembly/adapter arrangement remains to be recorded.

**Current result:** the new loss estimates agree around **0.39 dB/cm**, and the transmission reversals are consistent. The old coupler results above remain historical; see section 8 for the new coupler analysis. [Values and source hashes](../assets/deembedding/remeasurements_2026_12_13/metrics.json).

Regenerate this chapter with `python -m reports.coupler_line_remeasurements` from `Frontend/emerge`. It does not fit the couplers or run EMerge.

## 8. New horizontal and vertical couplers — December session

**Both boards give about 9 dB apparent directivity at 5.8 GHz.** Correcting the measured load and fitted receiver reflections gives roughly **10–11 dB at the connector planes**. H and V behave similarly. This session does not reproduce the higher isolation of some older measurements.

### 8.1 Measurements and direct result

All **32 planned files** are present: 16 per board, each with 1001 points over 5.3–6.3 GHz. The first 12 cover every port pair in both directions. The last four repeat the isolated paths with A/B swapped. Only this session's load assignments are used; the old vertical files remain excluded. Grey shading marks **5.725–5.875 GHz**.

![All input directions, raw through/coupled/isolated transmissions](../assets/deembedding/couplers_2026_12_13/transmissions.png)

For each driven port, the apparent directivity is the difference between its coupled and isolated transmission magnitudes:

$$
D_p=20\log_{10}\left|\frac{S_{c(p),p}}{S_{i(p),p}}\right|.
$$

The paired files use different receiver/load connections, so this raw ratio includes their effect. Through pairs are 1↔2 and 3↔4; coupled pairs 1↔3 and 2↔4; isolated pairs 1↔4 and 2↔3.

| Board, input | Raw through, dB | Raw coupled, dB | Raw isolated, dB | Raw D, dB | Corrected connector-plane D, dB |
|---|---:|---:|---:|---:|---:|
| H, P1 | -3.14 | -17.91 | -27.03 | 9.1 | 10.4 |
| H, P2 | -3.23 | -18.44 | -28.30 | 9.9 | 10.9 |
| H, P3 | -3.00 | -18.29 | -28.29 | 10.0 | 11.2 |
| H, P4 | -3.00 | -18.50 | -27.06 | 8.6 | 10.1 |
| V, P1 | -3.15 | -17.80 | -26.76 | 9.0 | 10.1 |
| V, P2 | -3.24 | -18.33 | -27.06 | 8.7 | 9.8 |
| V, P3 | -3.09 | -17.79 | -27.11 | 9.3 | 10.4 |
| V, P4 | -3.15 | -18.39 | -26.83 | 8.4 | 9.5 |

Values are at **5.8 GHz**. Through transmission is about −3 dB, coupling about −18 dB and isolation about −27 to −28 dB. The [new line measurements](#7-new-line-measurements--december-session) give about 0.39 dB/cm loss. The two 25.824 mm feeds alone therefore account for roughly **2.0 dB** of transmission loss; launches and the coupler add to that. This explains much of the loss, but does not restore directivity: equal matched attenuation on the coupled and isolated paths cancels in their ratio.

### 8.2 Connection checks

![Load swaps and forward/reverse transmission differences](../assets/deembedding/couplers_2026_12_13/connection_checks.png)

Swapping A/B changes isolation by at most **0.56 dB for H** and **0.13 dB for V** at 5.8 GHz. Across the 150 MHz target band the maxima are **0.64 / 0.26 dB**. Forward/reverse transmission differences reach **0.49 / 0.24 dB** in that band. Reversing the measurement also moves the receiver and loads, so these differences alone are not a violation of reciprocity.

### 8.3 Correcting the loads and receiver

Fit one reciprocal four-port matrix $N=N^T$ for the **whole board, including launches and feeds**. Its four reflections and six transmissions are independent; mirror symmetry is not imposed. The receiver reflection $\Gamma_r$ is also fitted. There are 22 real unknowns and 64 real observations per frequency, with equal weights on real and imaginary S11/S21 components.

For each file, assign the measured $\Gamma_A$, $\Gamma_B$ and fitted $\Gamma_r$ to its actual ports. With $G$ their diagonal matrix and zero at the driven port:

$$
a=e_p+Gb,\qquad b=Na,
\qquad a=(I-GN)^{-1}e_p.
$$

This solve includes all repeated reflections. The predicted observations are $b_p$ and $b_{\mathrm{RX}}$, for unit source incident wave. The resulting $N$ refers to matched external ports; **the launches are still present**.

![Raw and corrected directivity for every input, compared with the EMerge core](../assets/deembedding/couplers_2026_12_13/directivity.png)

At 5.8 GHz the corrected ranges are **10.1–11.2 dB for H** and **9.5–10.4 dB for V**. The no-lid core simulations give **22.2 dB in EMerge** and **20.6 dB in openEMS**, at different reference planes from these connector measurements. The earlier finite-copper EMerge curve, with a 2.5 mm PEC lid, is retained separately.

Across the full **5.725–5.875 GHz** band, the lowest corrected D over all four driven ports is **9.6 dB for H** and **8.8 dB for V**.

![Connector-plane reflections in magnitude and on a Smith chart](../assets/deembedding/couplers_2026_12_13/reflections.png)

The solid S11 curves and Smith charts refer to matched external ports after the same correction. Dashed S11 curves are the actual files with the receiver on the through port; they include its reflection. These remain board-level results, including the launches. Setting the assumed receiver reflection to zero and refitting changes D by less than 0.05 dB at 5.8 GHz for either board.

**Calibration assumption:** the complete A assembly was itself used as the LOAD standard when characterising A/B. Its absolute reflection is not independently known. Repeating the fit with $\Gamma_A=0$ changes D by at most **0.35 / 0.34 dB** over the target band; this tests only the small indicated A residual, not an unknown calibration bias. Main calibration used part of A. The fitted receiver terms are effective corrections within this model, not independent receiver measurements.

### 8.4 Predicting measurements left out of the fit

Fit only the first 12 files, then predict the four load-swapped files without refitting:

![Prediction of the four held-out isolated-path measurements](../assets/deembedding/couplers_2026_12_13/holdout.png)

In the target band, the largest isolation prediction errors are **0.43 dB for H** and **0.25 dB for V**. The corresponding S11 complex-amplitude RMS residuals are **0.035 / 0.033**. The shared model does not reproduce every connection exactly; its corrected D is an estimate, not a fully calibrated four-port measurement.

### 8.5 Coupler-only estimate with a shared launch model

**One common reciprocal launch is fitted from the horizontal 10/40/90 mm lines, then copied to all four coupler ports, for both H and V. Individual connectors are not fitted separately.** The connector-plane four-port $N$ in section 8.3 does have independent reflections at its four ports. That does not identify a separate launch behind each one.

The common launch has three complex parameters per frequency:

$$
E=\begin{pmatrix}e_{00}&h\\h&e_{11}\end{pmatrix},\qquad t=h^2.
$$

$e_{00}$ faces the connector, $e_{11}$ the track. Fit these together with propagation $\gamma$ and receiver reflection from the lines. Four choices of measured line subset give the curves below; these are alternative fits, not statistical error bounds.

For each 25.824 mm feed, let $x_f=e^{-\gamma\ell_f}$. Remove the four identical fixtures from $N$ using

$$
f_{11}=e_{00},\qquad f_{22}=e_{11}x_f^2,\qquad \tau=t x_f^2,
\qquad X=\frac{N-f_{11}I}{\tau},
\qquad S_{\mathrm{core}}=(I+f_{22}X)^{-1}X.
$$

The internal reference is the fitted track reference, assumed close to 50 Ω for the EMerge comparison. It is not an independent impedance measurement. The launch/line fits use 117 frequency samples, with 5 MHz spacing inside the target band; the connector-plane fits retain all 1001 points.

![Coupler-only directivity from the four measured-line launch fits](../assets/deembedding/couplers_2026_12_13/core_directivity_common_launch.png)

![Estimated core S11, S21, S31 and S41 with measured-line-subset ranges](../assets/deembedding/couplers_2026_12_13/core_sparams_common_launch.png)

The green and purple references are the **unshielded EMerge and PML openEMS core simulations**, both with εr=4.8, 35 µm PEC copper and the same lossy dielectric. At 5.8 GHz they give **22.2 dB** and **20.6 dB**, respectively. **Neither has a metal lid.** A brown Mur curve, when present, is a separate openEMS boundary control. The dotted black curve retains the earlier finite-copper EMerge result with a 2.5 mm PEC lid. See [[OpenEMS Coupler Cross-check|the controlled solver comparison]] for the boundary and loss changes. **These overlays do not change the measured-data fits.** Raw connector-plane plots include the physical launches and feeds; the core plots use the common-launch extraction described here.

With all three lines, **P1 core D at 5.8 GHz is 9.3 dB for H and 9.8 dB for V**. Across the four driven ports, the corresponding ranges are **9.0–10.6 dB** and **9.2–10.2 dB**. Removing launches can lower D if their reflections were helping cancellation.

**How much gain does the launch fit imply?** The ordinary one-way $20\log_{10}|h|$ is only +0.07 to +0.16 dB at 5.8 GHz. A stricter test asks for the largest total outgoing/incident power ratio for any simultaneous excitation at both launch ports:

$$
G_{\mathrm{worst}}=10\log_{10}\max_{a\ne0}\frac{\|Ea\|^2}{\|a\|^2}
=20\log_{10}\sigma_{\max}(E).
$$

That gives +0.8 to +1.2 dB (20–32% excess power for that particular excitation). The following table is at **5.8 GHz**, and D refers specifically to **input P1**:

| Line subset | Launch S21, dB | Worst-case launch gain, dB | H core D at P1, dB | V core D at P1, dB |
|---|---:|---:|---:|---:|
| 10+40+90 mm | +0.156 | +1.05 | 9.3 | 9.8 |
| 10+90 mm | +0.164 | +1.21 | 8.5 | 9.1 |
| 10+40 mm | +0.070 | +0.80 | 10.3 | 11.0 |
| 40+90 mm | +0.117 | +0.92 | 9.1 | 9.3 |

![One-way and worst-case gain of the four fitted common launches](../assets/deembedding/couplers_2026_12_13/launch_gain.png)

![Fresh lines versus one common-launch model](../assets/deembedding/couplers_2026_12_13/line_model_check.png)

**Interpretation:** these are useful approximate core estimates under the shared-launch assumption. They are retained despite the gain excess, rather than treated as exact physical launch models. The gain alone does not give a bound on D error: the reflection amplitudes/phases and the common-launch assumption matter too. The plot above shows the actual line-fit residuals, including differences between the two ends that one common launch cannot reproduce.

**Verdict:** the common-launch extraction places the core near **10 dB directivity**. H and V behave similarly. The unshielded simulation references above replace the old lid assumption, while retaining their solver differences. The measured estimates depend on using the line coupons' common launch for every coupler connector; the present data do not establish the individual launch errors or isolate the comb/material contribution.

[Numerical results](../assets/deembedding/couplers_2026_12_13/metrics.json) · [H input files and hashes](../assets/deembedding/couplers_2026_12_13/H_inputs.json) · [V input files and hashes](../assets/deembedding/couplers_2026_12_13/V_inputs.json).

### 8.6 Raw files and reproduction

| File | Source | Receiver | Load A | Load B | Raw files |
|---|---|---|---|---|---|
| 01 | P1 | P2 | P3 | P4 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_01_IN1_RX2_A3_B4.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_01_IN1_RX2_A3_B4.s2p) |
| 02 | P2 | P1 | P3 | P4 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_02_IN2_RX1_A3_B4.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_02_IN2_RX1_A3_B4.s2p) |
| 03 | P1 | P3 | P2 | P4 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_03_IN1_RX3_A2_B4.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_03_IN1_RX3_A2_B4.s2p) |
| 04 | P3 | P1 | P2 | P4 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_04_IN3_RX1_A2_B4.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_04_IN3_RX1_A2_B4.s2p) |
| 05 | P1 | P4 | P2 | P3 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_05_IN1_RX4_A2_B3.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_05_IN1_RX4_A2_B3.s2p) |
| 06 | P4 | P1 | P2 | P3 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_06_IN4_RX1_A2_B3.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_06_IN4_RX1_A2_B3.s2p) |
| 07 | P2 | P3 | P1 | P4 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_07_IN2_RX3_A1_B4.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_07_IN2_RX3_A1_B4.s2p) |
| 08 | P3 | P2 | P1 | P4 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_08_IN3_RX2_A1_B4.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_08_IN3_RX2_A1_B4.s2p) |
| 09 | P2 | P4 | P1 | P3 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_09_IN2_RX4_A1_B3.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_09_IN2_RX4_A1_B3.s2p) |
| 10 | P4 | P2 | P1 | P3 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_10_IN4_RX2_A1_B3.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_10_IN4_RX2_A1_B3.s2p) |
| 11 | P3 | P4 | P1 | P2 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_11_IN3_RX4_A1_B2.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_11_IN3_RX4_A1_B2.s2p) |
| 12 | P4 | P3 | P1 | P2 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_12_IN4_RX3_A1_B2.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_12_IN4_RX3_A1_B2.s2p) |
| 13 | P1 | P4 | P3 | P2 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_13_IN1_RX4_A3_B2.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_13_IN1_RX4_A3_B2.s2p) |
| 14 | P4 | P1 | P3 | P2 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_14_IN4_RX1_A3_B2.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_14_IN4_RX1_A3_B2.s2p) |
| 15 | P2 | P3 | P4 | P1 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_15_IN2_RX3_A4_B1.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_15_IN2_RX3_A4_B1.s2p) |
| 16 | P3 | P2 | P4 | P1 | [H](../../Coupon/measurements/2026-12-13-remeasurements/H_16_IN3_RX2_A4_B1.s2p) / [V](../../Coupon/measurements/2026-12-13-remeasurements/V_16_IN3_RX2_A4_B1.s2p) |

Reproduce from `Frontend/emerge`: `python -m reports.coupler_new_session`, then `python -m reports.coupler_new_fixture`, then `python -m reports.coupler_new_session_report`. These commands fit measured data; they do not run EMerge. The saved network archives retain all 1001 frequency results.

## Data and reproduction

From `Frontend/emerge`, with the project venv: `python -m reports.coupler_deembed`. The set-up figures come from `python -m reports.coupler_deembed_diagram`; wave-path, matrix and conditioning figures from `python -m reports.coupler_deembed_derivation`. Synthetic algebra checks: `python -m unittest tests.test_coupler_deembed_math`. No EM solve. All ten solves run in parallel and are cached in `results_deembed/`; the cache key includes the script and every input file hash. Sources and SHA-256 are listed in [metrics.json](../assets/deembedding/metrics.json); de-embedded core samples are in [deembedded_core.npz](../assets/deembedding/deembedded_core.npz).

The four-model comparison plots can be regenerated without fitting: `python -m reports.coupler_deembed_ranges`. They use the saved [complex samples for all variants](../assets/deembedding/fixture_variants.npz); [range_definition.json](../assets/deembedding/range_definition.json) lists exactly which four cases enter the main bands. The existing fitted results were reused for this plot update.

Historical extraction inputs: the horizontal line coupons (`coupon_revB_7628_horizontal_{10,40,90}mm_*`, 1 Nov), the [horizontal coupler files and loads](../../Coupon/measurements/coupler_coupon_revB_7628_horizontal/) (4 Nov), the [old vertical coupler files](../../Coupon/measurements/coupler_coupon_revB_7628_vertical/) (6 Dec, now excluded) and the [εr 4.8 EMerge comb](../assets/half_wave/comb_er4p8_wave_50ohm.s4p). Section 7 uses only the explicitly named new session files.
