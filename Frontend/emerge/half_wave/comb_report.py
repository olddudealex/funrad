"""Original-comb rerun figures and comparison text for the current design page."""
import json
import shutil
import numpy as np
import matplotlib.pyplot as plt
from . import plots as p
from .data import metrics,touchstone
from .analytical import db


def section(study,records):
    nominal=records['comb_nominal'];ctrl=records['comb_dk_reference']
    port=records['comb_port_check'];mesh=records['comb_mesh_check']
    case=study['comb_nominal']
    f,s,_=p.load(case);a=db(s[:,:,0]);d=a[:,2]-a[:,3]
    historical=p.HERE.parent/'results_redesign'/'final51_copper9_e61849bc8c'/'raw.npz'
    raw=np.load(historical);hf=raw['f'].reshape(-1)/1e9;ha=db(raw['Smat50'][:,:,0]);hd=ha[:,2]-ha[:,3]
    hi=np.argmin(abs(hf-5.8));ci=np.argmin(abs(f-5.8))
    legacy_min=float(hd[(hf>=5.725-1e-8)&(hf<=5.875+1e-8)].min())
    p.fem_response(case,'comb_updated_sparameters')
    for kind in ('layout','geometry','mesh_detail'):
        shutil.copy2(p.HERE/'results'/case/f'{kind}.png',p.ASSETS/f'comb_{kind}.png')
    touchstone(case,'comb_er4p8_wave_50ohm.s4p')
    fig,axes=plt.subplots(1,3,figsize=(14,4))
    datasets=[(hf,ha,'Historical: εr 4.4, legacy ports', '--'),
              (None,None,'Current WavePort: εr 4.4',':'),
              (f,a,'Current WavePort: εr 4.8','-')]
    cf,cs,_=p.load(study['comb_dk_reference'],points=3)
    datasets[1]=(cf,db(cs[:,:,0]),datasets[1][2],':')
    for freq,y,label,style in datasets:
        for ax,z in zip(axes,[y[:,2]-y[:,3],y[:,2],y[:,3]]):
            ax.plot(freq,z,marker='o',ms=4,ls=style,label=label)
    for ax,title,ylabel in zip(axes,['Directivity','P3 forward coupling','P4 isolation'],['D (dB)','S31 (dB)','S41 (dB)']):
        ax.set(xlim=(5.725,5.875),xlabel='Frequency (GHz)',ylabel=ylabel,title=title)
        ax.legend(fontsize=7)
    fig.suptitle('Original comb copper: separate the dielectric change from the model update')
    p.save(fig,'comb_model_update')
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    for role,label,n in [('comb_nominal','Nominal: 1.85 mm ports / 40 µm edges',11),
                          ('comb_port_check','2.30 mm ports',3),('comb_mesh_check','30 µm trace edges',3)]:
        freq,mat,_=p.load(study[role],points=n);y=db(mat[:,:,0])
        axes[0].plot(freq,y[:,2]-y[:,3],'o-',label=label)
        axes[1].plot(freq,y[:,2],'o-',label=label)
    axes[0].set(xlabel='Frequency (GHz)',ylabel='D (dB)',title='Original-comb numerical checks')
    axes[1].set(xlabel='Frequency (GHz)',ylabel='S31 (dB)',title='Coupling stability')
    for ax in axes:ax.legend(fontsize=8)
    p.save(fig,'comb_checks')
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    for design,label,coupled,isolated in [(case,'Original comb: P3 coupled',2,3),
                (study['nominal'],'Half-wave: P4 coupled',3,2)]:
        freq,mat,_=p.load(design);y=db(mat[:,:,0])
        axes[0].plot(freq,y[:,coupled]-y[:,isolated],'o-',label=label)
        axes[1].plot(freq,y[:,coupled],'o-',label=label)
    from coupon_10mm.report_revb_measurements import load as measurement
    root=p.VAULT/'Frontend'/'Coupon'/'measurements'
    hdir=root/'coupler_coupon_revB_7628_horizontal';vdir=root/'coupler_coupon_revB_7628_vertical'
    mf,mc=measurement(hdir/'S31_(loads_2a_4c).s2p')
    measured={}
    for fname,label in [('S41_(loads_2a_3b).s2p','Measured H, P2=a / P3=b'),
                        ('S41_(loads_2a_3c-tightened-fully).s2p','Measured H, P2=a / P3=c')]:
        qf,q=measurement(hdir/fname);assert np.array_equal(qf,mf)
        value=db(mc[:,1])-db(q[:,1]);mask=(mf>=5.725)&(mf<=5.875)
        axes[0].plot(mf[mask],value[mask],ls='--',lw=1,label=label)
        measured[label]=float(value[np.argmin(abs(mf-5.8))])
    vf,vc=measurement(vdir/'S31_(loads_2a_4c).s2p')
    _,vi=measurement(vdir/'S41_(loads_2a_3c).s2p')
    vd=db(vc[:,1])-db(vi[:,1]);mask=(vf>=5.725)&(vf<=5.875)
    axes[0].plot(vf[mask],vd[mask],ls=':',lw=1.5,label='Measured V, P2=a / P3=c')
    axes[0].set(xlabel='Frequency (GHz)',ylabel='Directivity / apparent directivity (dB)',title='Core FEM versus representative coupon recordings')
    axes[1].set(xlabel='Frequency (GHz)',ylabel='Forward sampling transmission (dB)',title='Core FEM: different coupled ports')
    for ax in axes:ax.legend(fontsize=7)
    p.save(fig,'comb_vs_halfwave')
    _,lossless,_=p.load(study['comb_lossless'],points=1)
    energy=float(np.max(abs(np.sum(abs(lossless)**2,axis=1)-1)))
    geom=json.loads((p.HERE/'results'/case/'geometry.json').read_text())
    current=float(d[ci]);horizontal_ac=measured['Measured H, P2=a / P3=c']
    vertical_ac=float(vd[np.argmin(abs(vf-5.8))])
    verdict=(f"The prediction changes from **{hd[hi]:.2f} to {current:.2f} dB at 5.8 GHz**. "
             f"The representative horizontal a/c recording gives **{horizontal_ac:.2f} dB apparent D**, "
             f"and vertical a/c **{vertical_ac:.2f} dB**. "
             "The updated model narrows the discrepancy but still does **not** explain the full measured deficit. "
             "It does not establish that the combs had no effect, or prove that weaving caused the remaining error. "
             "Load/launch reflections, as-built geometry and local dielectric variation remain separate hypotheses.")
    text=f'''## 8. Original comb rerun: fixed copper, updated model

The original **R058 / final51** copper polygons are imported directly from their saved layout, rather than redrawn: **L = 5.10 mm, width = 0.37 mm, coupled gap = 0.13 mm, three 0.10 mm fingers per side/end and 0.48 mm overlap**. The original 45° fanouts, 1.5 mm feeds, intact L2 and **13.113 × 6.870 mm** board/box footprint are retained. The outline SHA-256 is `{geom['outline_sha256']}`.

![Original copper used for the rerun](assets/half_wave/comb_layout.png)

This rerun uses **εr = 4.8, tanδ = 0.020, finite copper and WavePorts**, with eleven directly solved frequencies over **5.725–5.875 GHz**. The unchanged feeds are only 2.5 mm apart, so the original 1.85 mm port faces are used and checked against 2.30 mm faces; 5 mm faces would overlap. The original core is not given the half-wave design's new fanouts.

**For the comb, P3 is coupled and P4 isolated:** D = S31(dB) − S41(dB). For the half-wave candidate those roles are reversed. All comparisons below use the correct role for each geometry.

![Updated original-comb S-parameters](assets/half_wave/comb_updated_sparameters.png)

| Original comb | Coupling at 5.8 GHz | Isolation at 5.8 GHz | D at 5.8 GHz | Sampled minimum D, 150 MHz |
|---|---:|---:|---:|---:|
| Historical εr = 4.4, legacy ports | {ha[hi,2]:.2f} dB | {ha[hi,3]:.2f} dB | {hd[hi]:.2f} dB | {legacy_min:.2f} dB |
| Current WavePorts, εr = 4.4 | {ctrl['centre_db'][2]:.2f} dB | {ctrl['centre_db'][3]:.2f} dB | {ctrl['centre_db'][2]-ctrl['centre_db'][3]:.2f} dB | {ctrl['Dmin']:.2f} dB (3 points) |
| Current WavePorts, εr = 4.8 | {a[ci,2]:.2f} dB | {a[ci,3]:.2f} dB | {d[ci]:.2f} dB | {nominal['Dmin']:.2f} dB (11 points) |

![Original comb: historical and current material models](assets/half_wave/comb_model_update.png)

The two current cases hold geometry, port formulation and mesh rules fixed, so their difference tests Dk. The historical comparison also changes EMerge version and meshing, and should not be attributed to the port operator alone.

![Port-width and trace-edge checks on the original comb](assets/half_wave/comb_checks.png)

The wider-port control gives **{port['Dmin']:.2f} dB** sampled minimum D; the 30 µm-edge refinement gives **{mesh['Dmin']:.2f} dB**, versus **{nominal['Dmin']:.2f} dB** nominal. The nominal mesh has **{nominal['tetrahedra']:,} tetrahedra**, and the refined mesh **{mesh['tetrahedra']:,}**. The original-comb PEC/zero-loss control has maximum power-sum error **{energy:.2g}**, with S corrections disabled.

At 5.8 GHz the edge refinement lowers D by **{current-(mesh['centre_db'][2]-mesh['centre_db'][3]):.2f} dB**. Treat the nominal 25 dB result as approximate; the deepest isolation is more mesh-sensitive than coupling. These checks do not establish sub-dB directivity convergence.

![Original comb, half-wave candidate and representative measurements](assets/half_wave/comb_vs_halfwave.png)

**Verdict:** {verdict}

The dashed measurement curves are **apparent** directivity at connector planes, with different terminations and, for horizontal/vertical coupons, different sessions. They are representative recordings, not an independently de-embedded intrinsic result. The two horizontal ratios reuse the original S31 trace. The [measurement comparison](Archive/Coupler%20Measurement%20Comparison.md) retains the full load/reconnection analysis. The FEM curves exclude SMA connectors and long coupon access lines; ordinary equal matched feed loss would largely cancel in D, whereas feed/load reflections would not.

This compares an **unchanged, as-built comb layout** with the proposed half-wave candidate. It does not compare the best possible comb design retuned for εr = 4.8. [Updated original-comb four-port Touchstone](assets/half_wave/comb_er4p8_wave_50ohm.s4p).

'''
    from .comb_loading import section as loading_section
    return text+loading_section(case)
