"""Replace the Obsidian design page with the current εr=4.8 / wide-port study."""
import json
import shutil
import numpy as np
from . import plots as p
from .analytical import db
from .data import metrics,catalogue,touchstone

HERE=p.HERE
# The long note is archived; its generated links are relative to the parent folder.
REPORT=p.VAULT/'Frontend'/'Coupler'/'Archive'/'Half-wave Coupler Design full version.md'


def point_count(case,solver='corvid'):
    paths=[a for a in (HERE/'results'/case).glob(f'{solver}_*pt.npz')]
    assert len(paths)==1,(case,paths)
    return len(np.load(paths[0])['f'])


def common_delta(a,b):
    fa,sa,_=p.load(a,points=point_count(a));fb,sb,_=p.load(b,points=point_count(b))
    ia=[];ib=[]
    for i,f in enumerate(fa):
        hits=np.flatnonzero(abs(fb-f)<1e-6)
        if len(hits):ia.append(i);ib.append(int(hits[0]))
    assert ia
    sa,sb=sa[ia],sb[ib]
    da=db(sa[:,3,0])-db(sa[:,2,0]);dd=db(sb[:,3,0])-db(sb[:,2,0])
    return dict(S=float(np.max(abs(sa-sb))),D=float(np.max(abs(da-dd))),samples=len(ia),
                coupling=float(np.max(abs(db(sa[:,3,0])-db(sb[:,3,0])))))


def main():
    study=json.loads((HERE/'study.json').read_text())
    records={}
    for role,case in study.items():
        solver='sparta' if role=='solver_reference' else 'corvid'
        records[role]=metrics(case,point_count(case,solver),solver)
    nom=records['nominal'];pars=nom['parameters_mm'];case=study['nominal']
    narrow=common_delta(case,study['narrow_port'])
    wider=common_delta(case,study['wider_port'])
    edge=common_delta(case,study['edge_refinement'])
    portmesh=common_delta(case,study['port_refinement'])
    feed=common_delta(case,study['long_feed'])
    geom=json.loads((HERE/'results'/case/'geometry.json').read_text())
    _,line_wave,_=p.load(study['lossless_line_wave'],points=1)
    _,line_modal,_=p.load(study['lossless_line_modal'],points=1)
    _,coupler_pec,_=p.load(study['lossless_coupler'],points=1)
    energy_error=float(np.max(abs(np.sum(abs(coupler_pec)**2,axis=1)-1)))
    line_error=float(np.max(abs(np.sum(abs(line_wave)**2,axis=1)-1)))
    _,reference,_=p.load(study['solver_reference'],'sparta',1)
    solver_error=float(np.max(abs(line_wave-reference)))
    mode=json.loads((HERE/'modal_screen_er4p8.json').read_text())
    mode=next(a for a in mode if a['er']==4.8 and a['width']==.37 and a['gap']==.6 and a['grid_um']==5)
    # Read every required result first; an unfinished check must not replace the page.
    p.analytical();p.material_plot();p.solver_check(study['lossless_line_wave'],study['solver_reference'])
    p.fem_response(case,'final_sparameters');p.bidirectional(case)
    p.field_picture(case);p.phase_animation(case)
    p.power_audit([(study['lossless_line_modal'],'Uniform line: legacy ModalPort'),
                   (study['lossless_line_wave'],'Uniform line: WavePort'),
                   (study['lossless_coupler'],'Coupler: WavePort')])
    p.comparison([(study['narrow_port'],'3.7 mm port',3),(case,'5.0 mm port',11),
                  (study['wider_port'],'5.8 mm port',3)],
                 'port_width_check','Same coupler and reference planes; enlarge the port face only')
    p.comparison([(case,'70 µm edge target',11),(study['edge_refinement'],'50 µm edge target',3)],
                 'mesh_refinement','Trace-edge refinement; all cases use εr = 4.8 and WavePort')
    feed_corrected=p.feed_check(case,study['long_feed'],study['feed_extension'])
    p.comparison([(study['dk_low'],'εr = 4.7',3),(case,'εr = 4.8',11),(study['dk_high'],'εr = 4.9',3)],
                 'fem_material','Actual FEM sensitivity around the measurement-based nominal Dk')
    p.smith_chart([(case,'Nominal εr = 4.8'),(study['dk_low'],'εr = 4.7',3),(study['dk_high'],'εr = 4.9',3)])
    for image in ('layout','geometry','mesh','mesh_detail'):
        shutil.copy2(HERE/'results'/case/f'{image}.png',p.ASSETS/f'{image}.png')
    touchstone(case,'half_wave_current_50ohm.s4p')
    catalogue(list(records.values()))
    from .comb_report import section as comb_section
    original_comparison=comb_section(study,records)
    (p.ASSETS/'current_study.json').write_text(json.dumps(study,indent=2)+'\n')
    centre=nom['centre_db'];ranges=nom['ranges_db']
    band=lambda i:f'{ranges[i][0]:.2f}…{ranges[i][1]:.2f}'
    text=rf'''---
title: Half-wave Coupler Design
---

**FR-4 / 7628, εr = 4.8, 5.725–5.875 GHz.** The current uncompensated design gives **{nom['Dmin']:.1f}–{nom['Dmax']:.1f} dB forward directivity**, **{band(3)} dB coupling**, and **{band(1)} dB through transmission** in the 3-D model. All four ports are referenced to **50 Ω**.

The design uses wider, more separated wave ports and a power-conserving port formulation. This page presents the current model throughout; the earlier εr = 4.4 and narrow-port trials remain in the saved simulation directories.

## 1. Material assumption: start from the coupon

The [straight-line measurements](../Coupon/12_LINE_PARAMETERS_AND_MASK.md) give **εeff ≈ 3.34–3.45**. At the measured geometry—0.37 mm width, 35 µm copper and 0.2104 mm to L2—the single-line 2-D model gives **εeff = 3.439 for bulk εr = 4.8**. We use **4.8 as the working design value**, then check 4.7 and 4.9 with the same physical coupler.

![Measured delay and the material assumption](assets/half_wave/material_fit.png)

JLCPCB [lists 4.4 for 7628 prepreg](https://jlcpcb.com/impedance), which explains the historical starting value. The manufactured coupon's delay is more relevant to this design. Fitting εr to delay is not an independent measurement of bulk Dk; line geometry and residual launch error also enter the fit. Tanδ remains **0.020** as a modelling assumption; it has not been separately fitted to the measured loss.

## 2. Why a half-wave section can work without combs

The two strips support even and odd modes, with different dielectric filling and propagation speeds. The cross-section is solved with FR-4 and again with air, for each mode:

$$
Z_m=\frac{{1}}{{c\sqrt{{C'_m C'_{{m,\mathrm{{air}}}}}}}},\qquad
\varepsilon_{{\mathrm{{eff}},m}}=\frac{{C'_m}}{{C'_{{m,\mathrm{{air}}}}}},\qquad m=e,o.
$$

![Even and odd potentials at εr = 4.8](assets/half_wave/mode_fields.png)

At **εr = 4.8**, the 5 µm-grid extraction gives **Ze = {mode['ze']:.2f} Ω**, **Zo = {mode['zo']:.2f} Ω**, **εeff,e = {mode['ee']:.4f}**, **εeff,o = {mode['eo']:.4f}**. These four values belong to the same geometry; they are not independent slider settings. See the [2-D method and derivation](Quasi-static%202-D%20Solver.md).

'''
    text+=r'''For a uniform lossless modal line, let $\theta_m=2\pi fL\sqrt{\varepsilon_{\mathrm{eff},m}}/c$ and $r_m=Z_m/50\,\Omega$. Then:

$$
Q_m=2\cos\theta_m+j(r_m+r_m^{-1})\sin\theta_m,\qquad
T_m=\frac{2}{Q_m},\qquad
\Gamma_m=\frac{j(r_m-r_m^{-1})\sin\theta_m}{Q_m}.
$$

The physical ports follow by adding and subtracting the modes:

$$
S_{11}=\frac{\Gamma_e+\Gamma_o}{2},\quad
S_{21}=\frac{T_e+T_o}{2},\quad
S_{31}=\frac{\Gamma_e-\Gamma_o}{2},\quad
S_{41}=\frac{T_e-T_o}{2}.
$$

Near a mean half-wavelength, the modal reflections can nearly cancel at the **near end, P3**, while their different transmission phases produce coupling at the **far end, P4**. Thus **P4 samples forward power and P3 samples reverse power**. Physical port numbering is unchanged from the comb board; the coupled and isolated roles are reversed.

$$
D_{\mathrm{forward}}=20\log_{10}|S_{41}/S_{31}|,\qquad
D_{\mathrm{reverse}}=20\log_{10}|S_{32}/S_{42}|.
$$

Reference: Pozar, [*Microwave Engineering*, 4th ed., Chapter 7](https://bcs.wiley.com/he-bcs/Books?action=chapter&bcsId=6874&chapterId=74182&itemId=0470631554), with standard two-port conversion from Chapter 4. The [interactive modal model](coupled-line-length-explorer.html) uses the same modal decomposition.

'''
    text+=f'''The uniform lossless model gives a mean half-wave length of **{mode['mean_half_mm']:.3f} mm**. A scan of 2,001 lengths, scored by the worst directivity across the whole 150 MHz band, selects **{mode['length_mm']:.3f} mm**. This is a starting estimate for a uniform section, not the predicted optimum of the fanout-inclusive FEM geometry.

![Analytical length scan at the same εr = 4.8](assets/half_wave/analytical_length_map.png)

## 3. Physical geometry and reference planes

![Actual copper outline and port locations](assets/half_wave/layout.png)

![Actual three-dimensional FEM geometry](assets/half_wave/geometry.png)

| Parameter | Current model |
|---|---:|
| Uniform coupled length | {pars['length']:.3f} mm |
| Trace width / edge gap | {pars['width']:.2f} / {pars['gap']:.2f} mm |
| Feed centre spacing | {pars['feed_spacing']:.2f} mm |
| Straight feed before each fanout | {pars['feed']:.2f} mm |
| Port face width | {pars['port_width']:.2f} mm |
| Air above the substrate | {pars['air']:.2f} mm |
| Top copper / dielectric to L2 | 35 µm / 0.2104 mm |
| Bulk εr / tanδ | 4.8 / 0.020 |
| Copper conductivity | 5.8 × 10⁷ S/m; smooth copper |
| Full board/box footprint | {geom['total_length']:.3f} × {geom['board_width']:.3f} mm |

The two traces have identical 45° fanouts, without combs or intermediate jogs. L2 is continuous. Copper is orange, dielectric green, L2 blue-grey and the port planes purple. Images come from the actual CAD/mesh.

The ports terminate uniform microstrip feeds. A 5 mm face spans about **13.5 trace widths**, and the feeds are **6 mm apart**; the face edges remain separated by 1 mm. The ground-to-roof port height is **2.7104 mm**. Width and feed length are checked below rather than accepted from a dimensional rule alone.

The box has PEC exterior walls except at the ports. No SMA connectors, solder mask, copper roughness or coupon access lines are included. L3 and Bottom are screened by intact L2. Reported loss includes the explicit modelled feeds, so changing their length also changes physical attenuation and phase.

## 4. Port validation and solver

The current formulation is EMerge 3.0.10 **WavePort(number_of_modes=1)**. It uses the modal termination and power projection for the inhomogeneous microstrip cross-section. It is not the earlier local **ModalPort(modetype='TEM')** approximation. The spatial port faces are the same kind of plane in both cases; the boundary operator differs.

![Lossless power-conservation controls](assets/half_wave/power_audit.png)

On the **same uniform-line mesh**, the legacy setup gives **{np.sum(abs(line_modal[0,:,0])**2):.5f}** for Σ|Si1|², while WavePort gives **{np.sum(abs(line_wave[0,:,0])**2):.10f}**. On the full lossless four-port coupler, the maximum power-sum error across the four excitations is **{energy_error:.2g}**; on the line it is **{line_error:.2g}**. These checks use PEC, zero tanδ, and **no S-entry/column caps or imposed reciprocity**.

This resolves the lossless power-balance problem for the current model. The original-comb rerun below uses the same WavePort formulation and its own lossless control. These checks distinguish model revisions from unverified fabrication effects; they do not by themselves identify the cause of the measured discrepancy.

The solve uses **second-order field elements**, **CORVID 0.5.3**, relative residual target **10⁻⁹**, 8 CPU threads and one assembled frequency at a time. Eleven frequencies are directly solved from 5.725 to 5.875 GHz; lines join the samples. No fitted frequency sweep is used. The recorded nominal sweep takes **{nom['solve_seconds']:.1f} s**, with **{nom['peak_RAM_GB']:.1f} GB** peak working set.

![Algebraic solver check on the same line-control mesh](assets/half_wave/solver_check.png)

SPARTA 0.3.9 and CORVID agree within **{solver_error:.2g}** in the complex two-port S-matrix at 5.8 GHz. This checks the algebraic solvers on the smaller line control, not an independent EM formulation. [EMerge](https://pypi.org/project/emerge/3.0.10/) · [CORVID](https://pypi.org/project/corvid-solver/0.5.3/).

## 5. Predicted coupler response

![Current four S-parameters](assets/half_wave/final_sparameters.png)

| Quantity | At 5.8 GHz | Across 5.725–5.875 GHz |
|---|---:|---:|
| S11, input reflection | {centre[0]:.2f} dB | {band(0)} dB |
| S21, through | {centre[1]:.2f} dB | {band(1)} dB |
| S31, near-end isolation | {centre[2]:.2f} dB | {band(2)} dB |
| S41, far-end forward coupling | {centre[3]:.2f} dB | {band(3)} dB |
| Forward directivity | {centre[3]-centre[2]:.2f} dB | {nom['Dmin']:.2f}…{nom['Dmax']:.2f} dB |

![Forward and reverse sampling](assets/half_wave/bidirectional.png)

Excitation at P1 couples to P4; excitation at P2 couples to P3. The four-port solve checks both directions. All unused ports are matched to 50 Ω.

![Actual electric field at 5.8 GHz](assets/half_wave/{case}_fields.png)

The field slice is halfway through the dielectric, with P1 excited. The magnitude shows the weak wave developing towards P4; the real vertical field shows one RF phase.

![RF phase animation of the actual FEM field](assets/half_wave/rf_phase.gif)

The animation evaluates Re(Ez·exp(jφ)) from the saved complex field. A colour zero is an instantaneous field zero, not a power null.

## 6. Port size, distance and mesh checks

![Port-width comparison](assets/half_wave/port_width_check.png)

Changing only the port width from **3.7 to 5.0 mm**, with the same reference-plane locations, changes directivity by at most **{narrow['D']:.2f} dB** and coupling by **{narrow['coupling']:.3f} dB** at the three common frequencies. Increasing it again to **5.8 mm** changes D by at most **{wider['D']:.2f} dB**, with sampled minimum D **{records['wider_port']['Dmin']:.2f} dB**, versus **{nom['Dmin']:.2f} dB** at 5 mm. This is a width check of the WavePort model, not a comparison with the superseded narrow-feed geometry.

![Reference planes farther from the fanouts](assets/half_wave/feed_length_check.png)

Extending each uniform feed from **3.0 to 4.5 mm** changes raw directivity by up to **{feed['D']:.2f} dB**. This changes a physical line whose impedance is not exactly 50 Ω, so it also transforms the load seen by the coupler. We explicitly simulate the added **1.5 mm uniform line**, then remove its loss, phase and mismatch from all four ports. At the original reference planes, the maximum difference in D is **{feed_corrected['D']:.2f} dB** at the three common samples. The numerical inverse is checked by cascading the removed line back on and recovering the original result.

![Actual surface mesh](assets/half_wave/mesh.png)

![Actual mesh near a fanout](assets/half_wave/mesh_detail.png)

| Mesh target | Nominal | Trace-edge refinement |
|---|---:|---:|
| Trace surfaces | 0.20 mm | 0.16 mm |
| Trace edges | 0.070 mm | 0.050 mm |
| Port faces | 0.32 mm | 0.32 mm |
| Substrate domain | 0.65 mm | 0.65 mm |
| Tetrahedra | {nom['tetrahedra']:,} | {records['edge_refinement']['tetrahedra']:,} |
| Field order | 2 | 2 |

![Trace-edge refinement check](assets/half_wave/mesh_refinement.png)

The edge refinement changes directivity by at most **{edge['D']:.2f} dB** at 5.725/5.800/5.875 GHz, and the sampled minimum changes from **{nom['Dmin']:.2f} to {records['edge_refinement']['Dmin']:.2f} dB**. The deepest isolation dip remains mesh-sensitive; the 40 dB-level peak should not be read as a precise hardware prediction. Coupling changes by only **{edge['coupling']:.3f} dB**. Separately, refining the port-face target from **0.32 to 0.28 mm** changes D by **{portmesh['D']:.2f} dB** and coupling by **{portmesh['coupling']:.3f} dB** at 5.8 GHz. These are targeted checks; a three-point or one-point control is not presented as an eleven-point sweep.

The larger WavePort faces produce dense boundary terms. A 0.16 mm port-face attempt exhausted available RAM and was stopped without a result. The current port mesh keeps the conductor-edge refinement while limiting the larger face's distant mesh; its size targets and convergence checks are explicit above.

## 7. Sensitivity around εr = 4.8

![Full-FEM material sensitivity around the current nominal case](assets/half_wave/fem_material.png)

These are **the same geometry, ports and loss assumptions**, with bulk εr = **4.7 / 4.8 / 4.9**. The nominal curve has eleven direct samples; the two perturbed cases have the two edges and centre. Their sampled minimum directivities are **{records['dk_low']['Dmin']:.2f} / {nom['Dmin']:.2f} / {records['dk_high']['Dmin']:.2f} dB**. Length is held fixed; the perturbed cases are not individually retuned.

![Input reflection on a zoomed 50 Ω Smith chart](assets/half_wave/smith_chart.png)

This sensitivity plot describes the actual FEM candidate. The uniform analytical model above explains the mechanism and supplies a starting length; it is not substituted for the final model's tolerance response.

##COMB_COMPARISON##

## 9. Verdict and reproducibility

The plain half-wave geometry remains a candidate for forward/reflected power monitoring, with weaker coupling and no small comb features. The original-comb comparison uses the updated material model and WavePorts. Its separate network calculation includes measured loads, empirical feed loss/phase and passive launch-mismatch sensitivity. That sensitivity can produce substantial degradation, but does not identify the actual launch errors. The FEM curves themselves describe 50 Ω-terminated cores in the stated PEC boxes; the whole measured coupon has not been solved as one geometry.

[Current four-port Touchstone](assets/half_wave/half_wave_current_50ohm.s4p) · [Current run catalogue](assets/half_wave/run_catalogue.csv) · [Raw metrics and provenance](assets/half_wave/metrics.json) · [Study inputs](assets/half_wave/current_study.json) · [Code and Windows commands](../../../../Frontend/emerge/half_wave/README.md).

Geometry is in `geometry.py`, mesh/ports/solver in `run.py`, sequential checks in `validate.py`, saved-data handling in `data.py`, figures in `plots.py`, and this page in `report.py`. Old trials retain their own raw matrices, metadata and source snapshots; they are not mixed into the current nominal curves.
'''
    text=text.replace('##COMB_COMPARISON##',original_comparison)
    REPORT.write_text(text,encoding='utf-8')
    print('Replaced',REPORT,flush=True)


if __name__=='__main__':main()
