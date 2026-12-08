"""Rebuild the visual Obsidian report from completed, directly solved cases."""
import csv
import json
from pathlib import Path
import shutil
import numpy as np
from . import plots as p
from .analytical import db

HERE=Path(__file__).parent
REPORT=p.VAULT/'Frontend'/'Coupler'/'Half-wave Coupler Design.md'
ASSETS=p.ASSETS


def metrics(case,points=11,solver='corvid'):
    f,s,meta=p.load(case,solver,points)
    a=db(s[:,:,0]);d=a[:,3]-a[:,2]
    return dict(meta,case=case,points=points,solver=solver,frequency_GHz=f.tolist(),
                centre_db=a[np.argmin(abs(f-5.8))].tolist(),
                ranges_db=[[float(x.min()),float(x.max())] for x in a.T],
                Dmin=float(d.min()),Dmax=float(d.max()))


def band_text(pair):return f'{pair[0]:.2f}…{pair[1]:.2f}'


def touchstone(case,filename):
    f,s,_=p.load(case)
    lines=['! Half-wave FR-4 coupler. P1 input, P2 through, P3 near, P4 far.',
           '! Full reciprocal four-port FEM result; all ports referenced to 50 ohms.',
           '# GHz S RI R 50']
    for freq,m in zip(f,s):
        for col in range(4):
            vals=' '.join(f'{v.real:.12e} {v.imag:.12e}' for v in m[:,col])
            lines.append((f'{freq:.9f} ' if col==0 else ' '*12)+vals)
    (ASSETS/filename).write_text('\n'.join(lines)+'\n')


def main():
    cases=[('initial',11,'corvid'),('initial',1,'sparta'),('initial_sparta_reference',1,'sparta'),
           ('length_14p0',11,'corvid'),('length_13p8',3,'corvid'),('length_13p9',11,'corvid'),
           ('length_13p9_fine',11,'corvid'),('er4p8',11,'corvid'),('lossless_truePEC',11,'corvid'),('air4mm',3,'corvid'),
           ('er4p8_length13p5',11,'corvid')]
    rows=[metrics(*a) for a in cases]
    initial,_,reference,trial,bracket,base,fine,higher,lossless,air,retuned=rows
    rejected=metrics('lossless')
    rejected['interpretation_audit']=json.loads((HERE/'results'/'lossless'/'audit.json').read_text())
    rows.append(rejected)
    uncapped=metrics('lossless_unclipped',points=1)
    fine_uncapped=metrics('lossless_fine_unclipped',points=1)
    rows.extend([uncapped,fine_uncapped])
    _,raw_energy,_=p.load('lossless_unclipped',points=1)
    _,fine_energy,_=p.load('lossless_fine_unclipped',points=1)
    p0=np.sum(abs(raw_energy[0,:,0])**2)
    p1=np.sum(abs(fine_energy[0,:,0])**2)
    # All required inputs are read before any report replacement.
    p.analytical();p.solver_check();p.material_plot();p.search_plot();p.smith_chart();p.bidirectional()
    p.fem_response('length_13p9_fine','final_sparameters')
    p.field_picture('length_13p9_fine');p.phase_animation('length_13p9_fine')
    p.comparison([('length_13p9','70 µm edge target'),('length_13p9_fine','45 µm edge target')],
                 'mesh_refinement','Same physical design; second-order FEM on both meshes')
    p.comparison([('length_13p9','εr = 4.4'),('er4p8','εr = 4.8')],
                 'fem_material','Same outline and baseline mesh rules; change bulk Dk only')
    p.comparison([('length_13p9','FR-4 tanδ .02 + finite copper'),('lossless_truePEC','Zero loss / PEC diagnostic')],
                 'fem_loss','Loss diagnostic — not a manufacturable material comparison')
    p.comparison([('length_13p9','2.5 mm lid',11),('air4mm','4.0 mm lid',3)],
                 'fem_airbox','Increase lid height; directly solved samples are marked')
    p.comparison([('er4p8','εr 4.8; 13.9 mm'),('er4p8_length13p5','εr 4.8; 13.5 mm')],
                 'higher_dk_retune','Retune the length for the higher-Dk material hypothesis')
    p.fem_response('er4p8_length13p5','higher_dk_retuned_sparameters')
    p.field_picture('er4p8_length13p5')
    p.power_audit()
    p.modal_cancellation([('initial','Original analytical length'),('length_13p9','Shortened FEM candidate')])
    for name in ('layout','geometry','mesh','mesh_detail'):
        shutil.copy2(HERE/'results'/'length_13p9'/f'{name}.png',ASSETS/f'{name}.png')
    shutil.copy2(HERE/'results'/'length_13p9_fine'/'mesh_detail.png',ASSETS/'fine_mesh_detail.png')
    touchstone('length_13p9_fine','half_wave_er4p4_refined.s4p')
    touchstone('er4p8','half_wave_er4p8.s4p')
    touchstone('er4p8_length13p5','half_wave_er4p8_retuned.s4p')
    (ASSETS/'metrics.json').write_text(json.dumps(rows,indent=2)+'\n')
    flat=[]
    for r in rows:
        flat.append(dict(case=r['case'],solver=r['solver'],points=r['points'],
                         length_mm=r['parameters_mm']['length'],er=r['parameters_mm']['er'],
                         air_mm=r['parameters_mm']['air'],edge_mm=r['mesh']['edge'],
                         tetrahedra=r['tetrahedra'],Dmin_dB=r['Dmin'],
                         S11_dB=r['centre_db'][0],S21_dB=r['centre_db'][1],
                         S31_dB=r['centre_db'][2],S41_dB=r['centre_db'][3],
                         seconds=r['solve_seconds'],peak_RAM_GB=r['peak_RAM_GB'],
                         interpretation='Rejected ideal-PEC control' if r['case']=='lossless' else 'Usable'))
    with (ASSETS/'run_catalogue.csv').open('w',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=flat[0]);writer.writeheader();writer.writerows(flat)
    _,s,_=p.load('length_13p9');_,t,_=p.load('length_13p9_fine')
    mesh_delta=np.max(abs(s-t));d_delta=np.max(abs((db(s[:,3,0])-db(s[:,2,0]))-(db(t[:,3,0])-db(t[:,2,0]))))
    f,s,_=p.load('initial');_,t,_=p.load('initial_sparta_reference','sparta',1)
    solver_delta=np.max(abs(s[5]-t[0]))
    fa,sa,_=p.load('air4mm',points=3);_,sb,_=p.load('length_13p9')
    air_d=db(sa[:,3,0])-db(sa[:,2,0]);base_d=db(sb[[0,5,10],3,0])-db(sb[[0,5,10],2,0])
    air_delta=np.max(abs(air_d-base_d))
    geom=json.loads((HERE/'results'/'length_13p9'/'geometry.json').read_text())
    mode=json.loads((HERE/'modal_screen.json').read_text())
    mode=next(a for a in mode if a['gap']==.6 and a['grid_um']==5 and a['er']==4.4)
    title='---\ntitle: Half-wave Coupler Design\n---\n\n'
    intro=(f'**A plain half-wave FR-4 coupler is a credible next prototype for 5.725–5.875 GHz.** '
           f'The coupon-informed, higher-Dk candidate uses a **13.5 mm coupled section** and gives '
           f'**{retuned["Dmin"]:.1f}–{retuned["Dmax"]:.1f} dB directivity**, about '
           f'**{retuned["centre_db"][3]:.1f} dB coupling**, and **{-retuned["centre_db"][1]:.2f} dB simulated through loss**. '
           'That is the more relevant candidate if εr ≈ 4.8 explains the measured line delay.\n\n'
           'For comparison, '
           f'the refined εr = 4.4 model gives **{fine["Dmin"]:.1f}–{fine["Dmax"]:.1f} dB directivity**, '
           f'**{band_text(fine["ranges_db"][3])} dB forward coupling**, and '
           f'**{band_text(fine["ranges_db"][1])} dB through transmission**. '
           f'The same outline at εr = 4.8 gives **{higher["Dmin"]:.1f}–{higher["Dmax"]:.1f} dB directivity**; '
           f'shortening it to 13.5 mm gives **{retuned["Dmin"]:.1f}–{retuned["Dmax"]:.1f} dB** on the baseline mesh. '
           'These are new 3-D FEM results, not measurements of a new board.\n\n'
           '**Decision:** test this as the simple alternative to the comb design. '
           'It has no small interdigital features, but its cancellation still depends on electrical length. '
           'The measured coupon delay makes the higher-Dk check especially relevant. '
           '**Absolute loss remains provisional:** the lossless control exposed an unresolved port-power imbalance, documented below.\n\n'
           'Study date: **6 December 2026**. Material remains **FR-4 / 7628**. '
           'Design band: **5.8 GHz ±75 MHz**; no −15 dB coupling requirement.\n\n')
    theory=r'''## 1. Why half-wave can reverse the coupled port

The two coupled strips carry an **even mode** and an **odd mode**. Their effective permittivities differ, so their phase delays differ:

$$
\theta_m=\beta_m L=\frac{2\pi fL}{c}\sqrt{\varepsilon_{\mathrm{eff},m}},\qquad m=e,o.
$$

For each lossless uniform modal line, with $r_m=Z_m/50\,\Omega$, the standard transmission-line conversion gives:

$$
Q_m=2\cos\theta_m+j(r_m+r_m^{-1})\sin\theta_m,
\qquad T_m=\frac{2}{Q_m},
\qquad \Gamma_m=\frac{j(r_m-r_m^{-1})\sin\theta_m}{Q_m}.
$$

Adding and subtracting the modes gives the physical four-port response:

$$
S_{11}=\frac{\Gamma_e+\Gamma_o}{2},\quad
S_{21}=\frac{T_e+T_o}{2},\quad
S_{31}=\frac{\Gamma_e-\Gamma_o}{2},\quad
S_{41}=\frac{T_e-T_o}{2}.
$$

Near a mean half-wavelength, the two modal reflections can become nearly equal. Their **difference at P3 becomes small**. Their transmission phases remain different, so **P4 still receives power**. If both modal impedances were exactly 50 Ω, then:

$$
S_{41}=-j e^{-j\bar\theta}\sin(\Delta\theta/2),\quad
\bar\theta=\frac{\theta_e+\theta_o}{2},\quad
\Delta\theta=\theta_e-\theta_o.
$$

This is the useful trade: accept weaker coupling in exchange for an uncompensated, easily manufactured geometry. Equal modal speeds would remove this far-end coupling in the matched-line limit.

**Port positions stay fixed:** P1 upper left = input; P2 upper right = through; P3 lower left = near end; P4 lower right = far end. For this design, **P4 samples forward power** and **P3 samples reverse power**. The old comb coupler used the opposite coupled/isolated roles.

$$
D_{\mathrm{forward}}=20\log_{10}\left|\frac{S_{41}}{S_{31}}\right|.
$$

Reference: Pozar, [*Microwave Engineering*, 4th ed., Chapter 7, “Power Dividers and Directional Couplers”](https://bcs.wiley.com/he-bcs/Books?action=chapter&bcsId=6874&chapterId=74182&itemId=0470631554), with the standard two-port/ABCD conversion from Chapter 4. The unequal modal velocities are retained here. The [interactive modal model](coupled-line-length-explorer.html) shows the same equations.

## 2. Start from geometry, not independent slider values

We reuse the [quasi-static 2-D method](Quasi-static%202-D%20Solver.md). For each mode, solve once with FR-4 and once with air. Per-strip modal capacitances give:

$$
L'_m=\frac{1}{c^2 C'_{m,\mathrm{air}}},\qquad
Z_m=\frac{1}{c\sqrt{C'_m C'_{m,\mathrm{air}}}},\qquad
\varepsilon_{\mathrm{eff},m}=\frac{C'_m}{C'_{m,\mathrm{air}}}.
$$

All four modal inputs therefore come from **the same cross-section**. We do not independently set $Z_e\approx Z_o\approx50\,\Omega$ while retaining an unrelated velocity difference.

![Even and odd electrostatic fields for the new cross-section](assets/half_wave/mode_fields.png)

The image is a finite-difference potential solve for the actual **0.37 mm width / 0.60 mm gap**. Copper is outlined; the dashed line is the dielectric–air interface; the bottom line is L2. Contours show why the odd mode places a larger fraction of its field in air.

'''
    modal=(f'For εr = 4.4, h = 0.2104 mm and 35 µm copper, the 5 µm grid gives '
           f'**Ze = {mode["ze"]:.2f} Ω**, **Zo = {mode["zo"]:.2f} Ω**, '
           f'**εeff,e = {mode["ee"]:.4f}**, **εeff,o = {mode["eo"]:.4f}**. '
           f'The mean half-wave estimate is **{mode["mean_half_mm"]:.3f} mm**. '
           f'Scanning length to maximise the minimum directivity over the entire 150 MHz band gives '
           f'**{mode["length_mm"]:.3f} mm**, with **{mode["Dmin"]:.1f} dB** minimum directivity in the uniform, lossless model.\n\n')
    analytical=r'''![Analytical coupling versus gap](assets/half_wave/gap_tradeoff.png)

The 0.60 mm gap gives about −23 dB coupling. The gap sweep uses 5 µm cells for 0.40/0.60 mm and 10 µm for 0.25/0.80 mm. The coarser grid rounds the 35 µm copper to 40 µm; it is a screening comparison.

![Analytical length and frequency search](assets/half_wave/analytical_length_map.png)

This was a **one-dimensional minimax scan**, not gradient descent: hold the extracted modal values fixed, scan 2,001 lengths within ±5% of the mean half-wave estimate, and score each by its worst directivity across 101 frequencies. The centre-frequency null alone is not the objective.

![Uniform analytical response, with the 150 MHz band enlarged](assets/half_wave/analytical_response.png)

## 3. The actual 3-D model

![Copper layout and fixed port positions](assets/half_wave/layout.png)

![Three-dimensional EMerge geometry](assets/half_wave/geometry.png)

Copper is orange, FR-4 green, L2 blue-grey and modal planes purple. These pictures are rendered from the actual EMerge/Gmsh CAD surfaces. They are not an artist's model.

| Parameter | Value |
|---|---|
| Strip width / edge gap | 0.37 / 0.60 mm |
| Uniform coupled length, εr = 4.4 candidate | 13.90 mm |
| Uniform coupled length, εr = 4.8 candidate | 13.50 mm |
| Fanouts | One symmetric 45° level change at each end; no combs or intermediate jogs |
| Straight feed at each port | 1.50 mm |
| Feed centre spacing | 2.50 mm |
| Top copper / distance to L2 | 35 µm / 0.2104 mm |
| Nominal dielectric | εr = 4.4; tanδ = 0.020 |
| Copper conductivity | 5.8 × 10⁷ S/m; smooth surface |
| Solder mask / connector model | None |
| Reference planes | Four microstrip modal planes at the ends of the feeds |
| Port loads and reported reference | All 50 Ω |

'''
    geometry=(f'The illustrated 13.9 mm candidate has a board/box footprint of **{geom["total_length"]:.3f} × {geom["board_width"]:.3f} mm**. '
              f'The 13.5 mm candidate is **{geom["total_length"]-.4:.3f} × {geom["board_width"]:.3f} mm**. '
              'The lid is 2.50 mm above the top-copper base plane; dielectric occupies z = −0.2104…0 mm. '
              'L2 copper extends down to −0.2454 mm. Unassigned exterior faces are **PEC**, so this is a closed-box model. '
              'We also test a 4 mm lid below. L3 and Bottom are screened by intact L2 and are not included.\n\n'
              'Finite copper loss and dielectric loss are included. Copper roughness, connector launches and the long coupon feeds are outside these reference planes.\n\n')
    solver=f'''## 4. EMerge update and numerical setup

Updated from **2.8.9 to 3.0.10** for this study. The new environment is `.venv-emerge3`; the historical `.venv` is preserved. Exact versions are recorded in [the environment lock](../../../../Frontend/emerge/half_wave/environment-lock.txt).

- EMerge 3's compiled assembly and **second-order Nédélec fields**.
- **CORVID 0.5.3**, CPU, 8 threads, relative residual target **10⁻⁹**. Its Whitney-space direct preconditioner and sweep reuse reduce memory.
- **SPARTA 0.3.9** direct CPU solve for an independent algebraic check on the **same mesh**. This checks the linear solver, not a second electromagnetic formulation.
- One `run_sweep()` call per sweep; **11 directly solved frequencies**, 15 MHz spacing. Three-point cases are explicitly labelled.
- `frequency_groups=1` holds one assembled frequency system at a time; no fitted frequency response.
- All reported S matrices are referenced to **50 Ω**; native S and modal Z0 are also retained.

On the original 189,147-tetrahedron mesh, the full CORVID sweep took **{initial['solve_seconds']:.1f} s** and peaked at **{initial['peak_RAM_GB']:.1f} GB** working set. The one-frequency SPARTA reference took **{reference['solve_seconds']:.1f} s**, peaking at **{reference['peak_RAM_GB']:.1f} GB**. This is not a measured 2.8→3.0 speed ratio: the old version was not rerun on this geometry.

At 5.8 GHz, the maximum complex difference between CORVID and SPARTA is **{solver_delta:.2g}** across all 16 S entries. The initial CORVID sweep required 9 iterations per port initially and about 3 later, while retaining the coarse factors. Timing varies with other work on the PC.

![Direct versus iterative solver check](assets/half_wave/solver_check.png)

Sources: [EMerge 3.0.10 solver/API documentation](https://pypi.org/project/emerge/3.0.10/), [CORVID 0.5.3 method and sweep reuse](https://pypi.org/project/corvid-solver/0.5.3/). CPU double precision is used; no GPU accuracy trade is involved.

## 5. Follow the actual design decisions

1. **14.586 mm:** use the uniform analytical optimum unchanged, then add real fanouts, copper thickness and losses. Minimum D falls to **{initial['Dmin']:.1f} dB**.
2. **14.0 mm:** S31 worsened towards the high-frequency edge, suggesting that the cancellation lay below the band. Shorten the central section. Minimum D improves to **{trial['Dmin']:.1f} dB**.
3. **13.8 mm:** check the other side using the two band edges and centre. Minimum sampled D is **{bracket['Dmin']:.1f} dB**; the imbalance across the band reverses.
4. **13.9 mm:** interpolate between those trials, then solve all 11 frequencies. Minimum D is **{base['Dmin']:.1f} dB**. This is the selected length from the tested candidates, not a proven global optimum.
5. **Keep the outline fixed:** refine the mesh, change Dk, remove loss as a diagnostic, and increase lid height. These checks are not additional length optimisation.
6. **Higher-Dk retune:** the εr = 4.8 result moves the cancellation below the band. Extrapolating its complex S31/S21 trend suggests about 13.49 mm. Test **13.5 mm** over all 11 frequencies; minimum D becomes **{retuned['Dmin']:.1f} dB**. This additional candidate uses the baseline mesh.

The length choice used the trend in the **complex S31/S21** response and the worse band edge. It was physics-guided bracketing, not a multidimensional optimiser. The difference between the analytical and FEM optimum includes fanout coupling and discontinuities; it should not be read as a precisely extracted end correction.

![Every FEM length trial and the changing band minimum](assets/half_wave/fem_search.png)

![FEM modal-reflection cancellation at 5.8 GHz](assets/half_wave/modal_cancellation.png)

For these vectors we recover the full-geometry modes directly from FEM: Γe = S11 + S31, Γo = S11 − S31. The arrows add Γe/2 and −Γo/2; their small remainder is the isolated S31. This includes the fanouts and losses.

## 6. Nominal εr = 4.4 design: refined S-parameters and fields

![Selected geometry on the refined mesh: all four S-parameters](assets/half_wave/final_sparameters.png)

| Quantity | At 5.8 GHz | Across 5.725–5.875 GHz |
|---|---:|---:|
| S11, input reflection | {fine['centre_db'][0]:.2f} dB | {band_text(fine['ranges_db'][0])} dB |
| S21, through | {fine['centre_db'][1]:.2f} dB | {band_text(fine['ranges_db'][1])} dB |
| S31, near-end isolation | {fine['centre_db'][2]:.2f} dB | {band_text(fine['ranges_db'][2])} dB |
| S41, far-end forward coupling | {fine['centre_db'][3]:.2f} dB | {band_text(fine['ranges_db'][3])} dB |
| Forward directivity | {fine['centre_db'][3]-fine['centre_db'][2]:.2f} dB | {fine['Dmin']:.2f}…{fine['Dmax']:.2f} dB |

![Forward and reverse sampling on the full four-port model](assets/half_wave/bidirectional.png)

Exciting P2 sends power towards P1; its coupled output is P3 and isolated output P4. The full four-port solve therefore checks both detector directions. The small separation between the two curves is numerical asymmetry of the unstructured mesh.

![Actual selected-design electric field](assets/half_wave/length_13p9_fine_fields.png)

This is the solved electric field halfway through the dielectric, at 5.8 GHz, with P1 excited and other ports matched. Magnitude shows the weak wave building up towards P4. The second image shows the real vertical field at one RF phase.

![RF phase animation from the actual complex FEM field](assets/half_wave/rf_phase.gif)

The animation rotates the saved phasor through one RF cycle: Re(Ez·exp(jφ)). A moving colour zero is a zero of the instantaneous field, not a zero of transmitted power.

## 7. Mesh and box checks

![Actual surface mesh](assets/half_wave/mesh.png)

![Refined mesh at the coupled-section entrance](assets/half_wave/fine_mesh_detail.png)

| Mesh input | Baseline | Refined |
|---|---:|---:|
| Trace surface target | 0.20 mm | 0.15 mm |
| Explicit edge target | 0.070 mm | 0.045 mm |
| Port face target | 0.16 mm | 0.11 mm |
| Substrate domain target | 0.65 mm | 0.45 mm |
| Global wavelength fraction | 0.15 | 0.12 |
| Tetrahedra, 13.9 mm case | {base['tetrahedra']:,} | {fine['tetrahedra']:,} |
| Field order | 2 | 2 |
| Sweep time | {base['solve_seconds']:.1f} s | {fine['solve_seconds']:.1f} s |
| Peak working set | {base['peak_RAM_GB']:.1f} GB | {fine['peak_RAM_GB']:.1f} GB |

These are mesher targets, not identical tetrahedron edge lengths. Both results are complete FEM solutions; refinement tests how much the discretisation changes them.

![Direct comparison of the two meshes](assets/half_wave/mesh_refinement.png)

Maximum change over the 11 samples: **|ΔS| = {mesh_delta:.3g}**, **ΔD = {d_delta:.2f} dB**. Minimum D changes from **{base['Dmin']:.2f} to {fine['Dmin']:.2f} dB**. Refined-model reciprocity error is **{fine['reciprocity_max']:.2g}**; maximum S singular value is **{fine['max_singular_value']:.5f}**, consistent with a passive lossy network.

The **4 mm lid** check uses the baseline mesh rules and three frequencies, at 5.725/5.800/5.875 GHz. Its sampled minimum D is **{air['Dmin']:.2f} dB**, compared with **{base['Dmin']:.2f} dB** on the 2.5 mm baseline. The maximum change at those common samples is **{air_delta:.2f} dB**. This checks this lid-height change, not every possible enclosure.

![Lid-height comparison at directly solved frequencies](assets/half_wave/fem_airbox.png)

## 8. FR-4 uncertainty and the measured coupon

![Existing line delay compared with a bulk-Dk hypothesis](assets/half_wave/material_fit.png)

The [line measurements](../Coupon/12_LINE_PARAMETERS_AND_MASK.md) gave εeff ≈ **3.34–3.45**. Repeating the single-line 2-D calculation at the same 0.37 mm width gives **3.186 at εr = 4.4** and **3.439 at εr = 4.8**. Thus 4.8 is a useful higher-Dk model to test. It is not a separate bulk-Dk measurement: the line estimate also contains launch and extraction error.

![Same coupler at two material permittivities](assets/half_wave/fem_material.png)

With **the same 13.9 mm outline**, εr = 4.8 gives **{higher['Dmin']:.2f} dB minimum D**, **{band_text(higher['ranges_db'][3])} dB coupling**, and **{band_text(higher['ranges_db'][1])} dB through transmission**. This is a full 11-point lossy FEM sweep on the baseline mesh rules. Its comparison with εr = 4.4 above uses the same baseline rules.

Both material cases use uniform, isotropic FR-4. They do not model local weave differences between the two strips.

### Retune for the slower measured wave

The εr = 4.8 result above still uses the length chosen at 4.4. Its complex isolation trend suggests a shorter section, about **13.49 mm**. A new **13.50 mm** FEM case gives **{retuned['Dmin']:.2f}…{retuned['Dmax']:.2f} dB directivity**, **{band_text(retuned['ranges_db'][3])} dB coupling**, and **{band_text(retuned['ranges_db'][1])} dB through transmission**, over 11 directly solved frequencies.

![Higher-Dk length retune](assets/half_wave/higher_dk_retune.png)

![All four S-parameters for the higher-Dk retuned candidate](assets/half_wave/higher_dk_retuned_sparameters.png)

![Actual field of the 13.5 mm higher-Dk candidate](assets/half_wave/er4p8_length13p5_fields.png)

This is the more relevant length to test **if the 4.8 bulk-Dk hypothesis is confirmed**. It has not received a separate refined-mesh run; the refinement study above was on the 13.9 mm / 4.4 case. Keep the two candidates distinct rather than treating the material assumption as known.

![Input reflection on a zoomed Smith chart](assets/half_wave/smith_chart.png)

![Analytical one-at-a-time sensitivity](assets/half_wave/analytical_sensitivity.png)

The analytical sensitivity plot holds physical length fixed and changes one input at a time. It uses a consistent 10 µm grid, including its 40 µm rounded copper representation. The curves show trends; they are not combined manufacturing corners or additional FEM runs.

![Lossless versus physical-loss FEM diagnostic](assets/half_wave/fem_loss.png)

Turning off dielectric and copper loss changes the baseline sampled minimum D from **{base['Dmin']:.2f} to {lossless['Dmin']:.2f} dB**. The different modal attenuation changes cancellation, so adding loss does not necessarily reduce directivity. The lossless curve is a diagnostic, not expected PCB performance. Neither plot includes SMA connectors or the coupon's long access lines.

### A numerical issue found by the lossless control

![Lossless four-port energy-balance audit](assets/half_wave/power_audit.png)

An ideal, closed lossless four-port must satisfy Σ|Si1|² = 1. Here the 5.8 GHz result is **{p0:.5f} on the baseline mesh** and **{p1:.5f} on the refined mesh**. These two controls explicitly disable EMerge's S-column and single-entry caps. The apparent missing power is therefore **not explained by those corrections**, and must not be called PCB dissipation.

We also repeated the PEC setup with conductivity **10³⁰ S/m**, above EMerge's 10⁸ S/m PEC-volume threshold. The deficit persisted; a material-name/finite-conductivity change does not explain it. Its remaining cause—port projection, discretisation or another model/API detail—has not been established. Consequently, the quoted through-loss values remain provisional, and the lossless/physical-loss curves cannot yet be used as an accurate loss decomposition. Solver residual and reciprocity checks alone do not close this energy-balance check.

## 9. Practical decision and reproducibility

The half-wave approach shows the intended directional behaviour without comb compensation, with much larger feature clearances and about −23 dB sampling. For a comparative coupon I would prioritise the **13.5 mm / higher-Dk candidate**, because it uses the material hypothesis that matches the measured delay; keep the **13.9 mm** version as a useful comparison. **Before freezing a production design, resolve the lossless power-balance issue and refine the 13.5 mm candidate itself.** The current result is a promising design study, not a fully validated loss prediction or a production release.

Use the port roles above when connecting detectors. Non-ideal detector, antenna and termination impedances still create reflected waves; the simpler geometry does not remove that system effect. The available detector power is about 8 dB lower than for a −15 dB coupler, so check that against the detector's operating range.

**Retained data:** [refined 13.9 mm / εr = 4.4 Touchstone](assets/half_wave/half_wave_er4p4_refined.s4p) · [unchanged 13.9 mm / εr = 4.8](assets/half_wave/half_wave_er4p8.s4p) · [retuned 13.5 mm / εr = 4.8](assets/half_wave/half_wave_er4p8_retuned.s4p) · [complete run catalogue](assets/half_wave/run_catalogue.csv) · [full metrics and provenance](assets/half_wave/metrics.json).

**Code map and commands:** [half_wave/README.md](../../../../Frontend/emerge/half_wave/README.md). Geometry is in `geometry.py`; mesh and solver setup in `run.py`; the sequential checks in `validate.py`; analytical extraction in `analytical.py` and `material_screen.py`; figures in `plots.py`; this page in `report.py`. Large mesh and native FEM working files are regenerable and ignored; small raw complex matrices are retained.

'''
    table='### Every completed FEM solve\n\n| Case | L, mm | εr | Frequencies | Tetrahedra | Min D, dB | Purpose |\n|---|---:|---:|---:|---:|---:|---|\n'
    purposes=['Analytical starting length','Early single-frequency check; slightly different meshing wavelength',
              'SPARTA check on exactly the original mesh','Shorter length','Three-point bracket','Selected baseline',
              'Mesh refinement','Higher Dk, same outline','Zero-loss diagnostic','4 mm lid check','Higher-Dk length retune']
    for r,purpose in zip(rows,purposes):
        table+=f"| {r['case']} / {r['solver']} | {r['parameters_mm']['length']:.4f} | {r['parameters_mm']['er']:.1f} | {r['points']} | {r['tetrahedra']:,} | {r['Dmin']:.2f} | {purpose} |\n"
    table+='| lossless / corvid | 13.9000 | 4.4 | 11 | 183,571 | Excluded | Rejected ideal-loss control: PEC name retained finite conductivity; raw data and audit retained |\n'
    for r in (uncapped,fine_uncapped):
        table+=f"| {r['case']} / corvid | 13.9000 | 4.4 | 1 | {r['tetrahedra']:,} | {r['Dmin']:.2f} | Energy audit; S corrections disabled |\n"
    table+='\nFor a one-frequency row, “Min D” is simply the 5.8 GHz value. No failed or unfinished run is counted as a result.\n'
    REPORT.write_text(title+intro+theory+modal+analytical+geometry+solver+table,encoding='utf-8')
    print('Wrote',REPORT,flush=True)


if __name__=='__main__':main()
