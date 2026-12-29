"""Publish the no-lid comparison; boxed runs are diagnostic history only."""
import json,hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from .material_evaluation import ASSETS,ROOT
from .model import HERE
from .matched_report import db,directivity,style,save

EM=ROOT/'Frontend/emerge/half_wave/results'
REPORT=ROOT/'Notes/FunRad/Frontend/Coupler/OpenEMS Coupler Cross-check.md'
CASES={
 'fd_open':(HERE/'results/coupler_closed_probe_20um/network50.npz','openEMS · no lid, PEC copper','#aa4499','-'),
 'em_open':(EM/'unshielded_wave_target/reference.npz','EMerge · no lid, PEC copper','#009e73','--'),
 'fd_box':(HERE/'results/coupler_boxed_PEC_20um/network50.npz','openEMS · 2.5 mm PEC lid','#882255',':'),
 'em_box':(EM/'openems_box_PEC_conductive_FR4/reference.npz','EMerge · 2.5 mm PEC lid, PEC copper','#0072b2',':'),
 'em_old':(EM/'comb_er4p8_wave/corvid_11pt.npz','EMerge · old 2.5 mm lid, finite Cu','#555555','-.')}
MUR=HERE/'results/coupler_mur_PEC_20um/network50.npz'
if MUR.exists():CASES['fd_mur']=(MUR,'openEMS · Mur boundary control','#cc6677','--')


def main():
    arrays={k:dict(np.load(v[0])) for k,v in CASES.items()}
    metrics={}
    for k,d in arrays.items():
        f=d['f']/1e9;s=d['Smat50'];i=np.argmin(abs(f-5.8));D=directivity(s)
        band=(f>=5.725-1e-8)&(f<=5.875+1e-8)
        metrics[k]=dict(S1_5p8_dB=db(s[i,:,0]).tolist(),D_5p8_dB=float(D[i]),
            D_min_target_dB=float(D[band].min()),D_slope_dB_per_GHz=float(np.polyfit(f[band]-5.8,D[band],1)[0]),
            reciprocity_max=float(abs(s-s.transpose(0,2,1)).max()),
            max_network_sigma=float(np.linalg.svd(s,compute_uv=False)[:,0].max()))
        assert np.isfinite(s).all()
    for k,name in [('fd_open','unshielded_openems_network50.npz'),('em_open','unshielded_emerge_network50.npz')]:
        d=arrays[k];np.savez_compressed(ASSETS/name,f=d['f'],Smat50=d['Smat50'])
    if 'fd_mur' in arrays:
        d=arrays['fd_mur'];np.savez_compressed(ASSETS/'mur_openems_network50.npz',f=d['f'],Smat50=d['Smat50'])
    fig,(ax,bx)=plt.subplots(1,2,figsize=(11,4.7),constrained_layout=True)
    copper=json.loads((HERE/'copper_outline.json').read_text());L=copper['info']['total_x']
    for poly in copper['polygons']:
        xy=np.array(poly);ax.fill(xy[:,0],xy[:,1],color='#c57c37')
    for y in [-8,8]:ax.plot([0,L],[y,y],'--',color='#0072b2')
    ax.text(L/2,6,'Absorbing sides\nNo PEC side walls',ha='center',color='#0072b2')
    ax.set(xlim=(-1,L+1),ylim=(-9,9),xlabel='x (mm)',ylabel='y (mm)',aspect='equal',title='Unshielded comb: plan view')
    bx.add_patch(Rectangle((-8,-.2104),16,.2104,color='#70ac83'))
    bx.plot([-8,8],[-.2104,-.2104],color='#333333',lw=2)
    bx.plot([-8,8],[8,8],'--',color='#0072b2',lw=2)
    for y in [-8,8]:bx.plot([y,y],[-.2104,8],'--',color='#0072b2')
    bx.text(0,6.8,'Open boundary / absorber',ha='center',color='#0072b2')
    bx.plot([-3.435,3.435],[2.5,2.5],':',color='#888888')
    bx.text(0,3.0,'Historical 2.5 mm PEC lid: removed',ha='center',color='#777777',fontsize=9)
    for y in [-.25,.25]:bx.add_patch(Rectangle((y-.185,0),.37,.035,color='#c57c37'))
    bx.text(0,-1.2,'Continuous L2 remains the ground',ha='center',fontsize=9)
    bx.set(xlim=(-9,9),ylim=(-2,9),xlabel='y (mm)',ylabel='z (mm)',aspect='equal',title='No conducting cover above the PCB')
    save(fig,'unshielded_boundaries.png')
    fig,axes=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
    for col,ax in enumerate(axes.flat):
        for k in ['em_old','em_open','fd_open']+(['fd_mur'] if 'fd_mur' in arrays else []):
            _,label,color,ls=CASES[k];d=arrays[k]
            ax.plot(d['f']/1e9,db(d['Smat50'][:,col,0]),color=color,ls=ls,lw=1.6,label=label,marker='o' if k=='em_open' else None,ms=3)
        style(ax,f'S{col+1}1 (dB)');ax.set_title(f'Coupler core · S{col+1}1');ax.legend(fontsize=7)
    save(fig,'unshielded_coupler_sparameters.png')
    fig,(ax,bx)=plt.subplots(1,2,figsize=(12,4.8),constrained_layout=True)
    for k,d in arrays.items():
        _,label,color,ls=CASES[k];D=directivity(d['Smat50'])
        ax.plot(d['f']/1e9,D,color=color,ls=ls,lw=1.6,label=label,marker='o' if k=='em_open' else None,ms=3)
        bx.plot(d['f']/1e9,D,color=color,ls=ls,lw=1.6,label=label,marker='o' if k=='em_open' else None,ms=3)
    style(ax,'Directivity (dB)');style(bx,'Directivity (dB)')
    ax.set_title('No lid is the measurement reference');bx.set(xlim=(5.725,5.875),title='Target-band slope')
    ax.legend(fontsize=7);bx.legend(fontsize=7);save(fig,'unshielded_directivity.png')
    fig,(cx,mx)=plt.subplots(1,2,figsize=(11.5,4.8),constrained_layout=True)
    for k in ['fd_open','em_open']+(['fd_mur'] if 'fd_mur' in arrays else []):
        d=arrays[k];f=d['f']/1e9;s=d['Smat50'];r=s[:,3,0]/s[:,2,0]
        _,label,color,ls=CASES[k];q=np.array([r[np.argmin(abs(f-v))] for v in [5.725,5.8,5.875]])
        cx.plot(q.real,q.imag,'o'+ls,color=color,lw=1.5,ms=4,label=label)
        cx.plot(q[1].real,q[1].imag,'*',color=color,ms=12,markeredgecolor='black',markeredgewidth=.4)
        mx.plot(f,abs(r),color=color,ls=ls,lw=1.5,label=label)
        metrics[k]['leakage_ratio_5p8']=[float(q[1].real),float(q[1].imag)]
        metrics[k]['leakage_phase_5p8_deg']=float(np.angle(q[1],deg=True))
    cx.axhline(0,color='#777777',lw=.8);cx.axvline(0,color='#777777',lw=.8)
    cx.plot(0,0,'kx',ms=7);cx.annotate('Perfect cancellation',xy=(0,0),xytext=(-.045,-.035),arrowprops=dict(arrowstyle='->'),fontsize=9)
    cx.set(xlabel='Re(S41 / S31)',ylabel='Im(S41 / S31)',aspect='equal',xlim=(-.12,.12),ylim=(-.06,.08),title='Residuals on opposite sides of zero')
    cx.grid(alpha=.22);cx.legend(fontsize=8,loc='upper left')
    style(mx,'|S41 / S31|');mx.set(xlim=(5.725,5.875),ylim=(.07,.115),title='One moves towards zero; the other away')
    mx.legend(fontsize=8);save(fig,'unshielded_complex_leakage.png')
    vi=EM/'unshielded_wave_target/voltage_current.npz'
    vi_text='The local voltage/current extraction is experimental and is not used as the published EMerge reference. The native WavePort power projection is retained.'
    if vi.exists():
        v=dict(np.load(vi));sv=v['Smat50'];fv=v['f']/1e9;dv=directivity(sv)
        metrics['em_open_VI']=dict(f_GHz=fv.tolist(),D_dB=dv.tolist(),
            max_network_sigma=float(np.linalg.svd(sv,compute_uv=False)[:,0].max()),
            reciprocity_max=float(abs(sv-sv.transpose(0,2,1)).max()))
        fig,ax=plt.subplots(figsize=(8,4.6),constrained_layout=True)
        for k in ['fd_open','em_open']:
            d=arrays[k];_,label,color,ls=CASES[k]
            ax.plot(d['f']/1e9,directivity(d['Smat50']),color=color,ls=ls,label='openEMS · V/I probes' if k=='fd_open' else 'EMerge · modal projection')
        ax.plot(fv,dv,'ko-',ms=4,label='EMerge · local V/I (diagnostic)')
        style(ax,'Directivity (dB)');ax.set(xlim=(5.725,5.875),ylim=(19.1,22.9),title='Same EMerge fields: two port readouts')
        ax.legend(fontsize=8);save(fig,'unshielded_port_readout.png')
        vi_text=f'''![Modal versus local V/I extraction](assets/openems_checks/unshielded_port_readout.png)

The EMerge fields are also integrated along the same voltage path and full-thickness current contour used in openEMS. With currents defined into the core,

$$a=(V+50I)/2,\quad b=(V-50I)/2,\quad S=BA^{{-1}}.$$

This gives P1 directivity **{dv[0]:.2f}, {dv[1]:.2f}, {dv[2]:.2f} dB** at 5.725, 5.8 and 5.875 GHz. It changes only the readout of the same fields, not the geometry, material or fit. It shifts the centre result by about 1.5 dB but **retains the positive slope**. A separate local-integration line check differed by 0.12 dB in S21 from the validated line result, so this is a diagnostic, not a more accurate replacement chosen because it agrees at 5.8 GHz.'''
    metrics['source_sha256']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [*[v[0] for v in CASES.values()],Path(__file__)]}
    (ASSETS/'unshielded_comparison.json').write_text(json.dumps(metrics,indent=2)+'\n')
    fdm,emm=metrics['fd_open'],metrics['em_open']
    rows='\n'.join(f'| S{j+1}1 | {fdm["S1_5p8_dB"][j]:.2f} | {emm["S1_5p8_dB"][j]:.2f} |' for j in range(4))
    slopes='\n'.join(f'| {CASES[k][1]} | {m["D_5p8_dB"]:.2f} | {m["D_slope_dB_per_GHz"]:+.1f} |' for k,m in metrics.items() if k in CASES)
    same_slope=fdm['D_slope_dB_per_GHz']*emm['D_slope_dB_per_GHz']>0
    trend=('Both unshielded models now have the same directivity-slope sign.' if same_slope else
           '**The PML baseline and native EMerge still have opposite slope signs.** Removing the lid and matching the loss law has not resolved that difference.')
    mur_text=''
    if 'fd_mur' in metrics:
        m=metrics['fd_mur'];agrees=m['D_slope_dB_per_GHz']*emm['D_slope_dB_per_GHz']>0
        mur_text=f'''### Match the first-order radiation treatment

One additional openEMS control changes **only** the top and side absorbers from PML to **Mur**. Geometry, grid, losses, source pulse and current probes are unchanged. Both use a first-order outgoing normal-wave approximation; their discretizations and oblique-wave reflections need not be identical. The feed termination methods still differ.

At 5.8 GHz the Mur control gives **{m['D_5p8_dB']:.2f} dB**, compared with **{fdm['D_5p8_dB']:.2f} dB for PML** and **{emm['D_5p8_dB']:.2f} dB for EMerge**. Its target-band slope is **{m['D_slope_dB_per_GHz']:+.1f} dB/GHz**. {'It has the same slope sign as EMerge; the absorber treatment therefore contributes to the original reversal.' if agrees else 'It retains the decreasing slope; changing the openEMS absorber does not remove the reversal.'} The PML result is retained explicitly; no control is selected merely because it agrees better.

The brown Mur curve is also shown in the measurement overlays as a boundary control. [Complex Mur-control S](assets/openems_checks/mur_openems_network50.npz).
'''
    note=rf'''---
title: OpenEMS Coupler Cross-check
---

# OpenEMS coupler cross-check

**The coupon was measured without a lid.** The current comparison therefore uses open radiation boundaries in both solvers. Historical EMerge design sweeps used a **2.5 mm PEC lid**; those curves are explicitly labelled as boxed results below.

## 1. Common geometry and material

The exact original comb polygons are reused: 0.37 mm strip width, 0.13 mm gap, 5.10 mm uniform coupled section, 35 µm top copper and 0.2104 mm to L2. No SMA launches, solder mask or fitted hardware errors are added to these core simulations. All S-parameters are referenced to **50 Ω**.

![No lid: radiation boundaries replace the old conducting cover](assets/openems_checks/unshielded_boundaries.png)

| Setting | No-lid comparison |
|---|---|
| Bulk εr | 4.8 in both |
| Top copper / ground | PEC in both |
| Dielectric loss | Constant conductivity 0.03097618 S/m in both |
| Equivalent loss tangent | 0.020 at 5.8 GHz; varies as 1/f |
| Air region | y=±8 mm; upper boundary z=8 mm; no PEC lid or side walls |
| openEMS outer absorption | PML; uniform 6 mm port tails; probes at original core ends |
| EMerge outer absorption | First-order radiation BC on air; outgoing-wave impedance on exposed substrate edges; WavePorts at core ends |

**The physical environment is open in both; the numerical absorbers and port terminations differ.** This is not a claim that a finite radiation boundary and PML have identical errors. EMerge's 8 mm top boundary is an absorber, not a metal cover. The original 2.5 mm box is not used as the measurement reference.

The EMerge modal apertures remain 1.85 mm wide and 2.5 mm high at the two ends. Their outer edges truncate the mode calculation; **there is no PEC lid at that height over the coupler**, and the end faces outside the apertures are absorbing. This separates port dimensions from a physical shielding cover. The no-lid EMerge check directly solves the target-band edges and centre; it is not extrapolated across the 1 GHz plot.

![Material estimate from measured line delay](assets/openems_checks/material_evaluation.png)

At 5.8 GHz, the latest 90/10 mm line pair gives **εeff≈3.451**, mapping to **bulk εr≈4.82** in the saved 2-D model. The 40/10 pair gives **3.513 → 4.92**. The longer pair is less sensitive to a fixed launch phase error; 4.8 remains the working value. This is a geometry-dependent material estimate.

## 2. Corrected probes and four-port reconstruction

![Straight-line validation](assets/openems_checks/straight_probe_validation.png)

The corrected current contour encloses the entire copper, z=−0.01753…+0.05250 mm. The straight-line check gives **48.46 Ω in openEMS / 47.93 Ω in EMerge**, versus the erroneous old **79.96 Ω**. Straight-line S21 agrees within **0.01 dB at 5.8 GHz**. This control validates the readout on a uniform line; it does not establish coupler convergence.

For openEMS, two independent excitations and the verified 180° copper/grid rotation supply four independent columns. With all incident and outgoing waves retained,

$$B=SA,\qquad S=BA^{{-1}}.$$

This removes unwanted incident waves at the other ports. It does not impose separate x/y mirror symmetry.

## 3. No-lid results: the measurement reference

![Unshielded S-parameter comparison](assets/openems_checks/unshielded_coupler_sparameters.png)

| At 5.8 GHz, P1 driven | openEMS, no lid | EMerge, no lid |
|---|---:|---:|
{rows}
| Directivity | {fdm['D_5p8_dB']:.2f} dB | {emm['D_5p8_dB']:.2f} dB |

The P1 minimum over 5.725–5.875 GHz is **{fdm['D_min_target_dB']:.2f} dB** in openEMS and **{emm['D_min_target_dB']:.2f} dB** in EMerge. These remain simulated core values, not corrected measurements.

## 4. Why were the slopes opposite?

![No-lid and controlled closed-box directivity](assets/openems_checks/unshielded_directivity.png)

| Model | D at 5.8 GHz, dB | Slope in target band, dB/GHz |
|---|---:|---:|
{slopes}

Slope is a straight-line fit to directly computed samples in 5.725–5.875 GHz; a positive value means D rises with frequency.

The closed-box control uses identical core walls and apertures, PEC copper and the same dielectric conductivity. It still gives **{metrics['fd_box']['D_slope_dB_per_GHz']:+.1f} versus {metrics['em_box']['D_slope_dB_per_GHz']:+.1f} dB/GHz**. Thus the original loss/boundary mismatch was not, by itself, the explanation. {trend}

{mur_text}

Directivity depends on a small residual after cancellation:

$$r(f)=S_{{41}}/S_{{31}},\qquad D(f)=-20\log_{{10}}|r(f)|.$$

![Complex leakage: the two models predict different cancellation residuals](assets/openems_checks/unshielded_complex_leakage.png)

At 5.8 GHz the residual phase is **{metrics['fd_open']['leakage_phase_5p8_deg']:.1f}° in PML openEMS** and **{metrics['em_open']['leakage_phase_5p8_deg']:.1f}° in native EMerge**. These residuals have opposite real signs. EMerge moves towards the cancellation zero as frequency rises; PML openEMS moves away. **This shows why the original curves have opposite slopes.** The Mur control tests one source of the displaced cancellation. The through and coupled phases differ by only about 5°, so a common delay offset does not explain the roughly 160° leakage-phase difference. The local V/I diagnostic below also retains the opposite residual sign.

Agreement in the much larger through signal does not ensure agreement in this residual. The saved EMerge edge-refinement control shifts D by about 1.5 dB at 5.8 GHz while retaining a positive slope. Apart from the boundary contribution tested above, the contributions of Cartesian geometry representation, field discretization and port extraction/termination have **not** been separated.

The 0.10 mm comb fingers span only five 20 µm cells. The present FDTD grid does not enforce the recommended conductor-edge placement everywhere; [openEMS documents the sensitivity of microstrip impedance and propagation to edge placement](https://docs.openems.de/en/latest/concepts/mesh.html). This is a concrete remaining numerical difference, not evidence that the hardware comb failed.

## 5. Port-readout diagnostic

{vi_text}

## 6. Measurements and future shielding

The no-lid curves are overlaid on the [archived November comparison](Archive/Coupler%20Measurement%20Comparison.md) and the [December H/V extraction](Coupler%20Connector%20De-embedding.md#3-results). Legends name **EMerge** and **openEMS**, with no-lid versus historical boxed conditions. Measured-data fits are unchanged. Raw measurements include the long feeds and SMA launches; common-launch core estimates retain their stated assumptions.

The earlier 2-D lid-height check concerns a uniform coupled cross-section. Its small change in modal impedance/coupling does not prove that the full compensated coupler's isolation is unchanged. The earlier conclusion that no 3-D enclosure check was needed has been removed. A future lid above 2.5 mm is not modelled as 2.5 mm by default: its actual height and walls need to be specified.

## Reproduce

`Frontend/emerge`: `python -m half_wave.openems_open_reference --solver corvid --target-only --abc-order 1 --case unshielded_wave_target` (no-lid comb). `Frontend/openems`: `python -m coupler.unshielded_report`. Measurement overlays: `python -m reports.coupler_measurements`, `python -m reports.coupler_deembed_ranges`, `python -m reports.coupler_new_session_report`, using the EMerge environment.

[Numerical comparison and source hashes](assets/openems_checks/unshielded_comparison.json) · [openEMS complex S](assets/openems_checks/unshielded_openems_network50.npz) · [EMerge complex S](assets/openems_checks/unshielded_emerge_network50.npz) · [Closed-box diagnostic](assets/openems_checks/matched_comparison.json).
'''
    REPORT.write_text(note,encoding='utf-8')
    print(json.dumps({k:v for k,v in metrics.items() if k!='source_sha256'},indent=2))


if __name__=='__main__':main()
