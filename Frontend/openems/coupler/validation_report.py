"""Publish the straight-line probe check and corrected four-port comparison."""
import json,hashlib,argparse,time
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .model import build,HERE
from .validation_pipeline import CASE,reconstruct
from .material_evaluation import ASSETS,ROOT

REPORT=ROOT/'Notes/FunRad/Frontend/Coupler/OpenEMS Coupler Cross-check.md'


def index_link():
    index=ROOT/'Notes/FunRad/index.md';text=index.read_text(encoding='utf-8')
    entry='    - [[Frontend/Coupler/OpenEMS Coupler Cross-check|OpenEMS — independent solver check]]\n'
    if 'Frontend/Coupler/OpenEMS Coupler Cross-check' not in text:
        marker='    - [[Frontend/Coupler/Half-wave Coupler Design|Half-wave coupler — new FR-4 design]]\n'
        if marker in text:index.write_text(text.replace(marker,marker+entry),encoding='utf-8')


def progress_report(line):
    REPORT.write_text(f'''---
title: OpenEMS Coupler Cross-check
---

# OpenEMS coupler cross-check

**Straight-line probe check passed. The corrected coupler reruns are in progress.**

## Material assumption

Both solvers use **bulk εr=4.8**, above the original 4.4 assumption. The latest
phase-ratio measurements give **εeff≈3.451 (90/10 mm)** and **3.513 (40/10 mm)**.
Mapping these through the saved 2-D cross-section model gives **bulk εr≈4.82
and 4.92**. The longer pair is less sensitive to a fixed launch phase error,
so 4.8 remains the working value. This is a geometry-dependent isotropic
model estimate, rather than a separate absolute material measurement.

![Bulk material estimate from measured line delay](assets/openems_checks/material_evaluation.png)

The model predicts εeff=3.186 at bulk 4.4 and 3.439 at bulk 4.8.
Measured εeff includes the field in air and must not be used directly as bulk εr.

## Straight-line validation

The current contours now enclose the entire 35 µm copper, spanning
z=−0.01753 to +0.05250 mm. The old and corrected probes record the same fields.

![Straight-line validation](assets/openems_checks/straight_probe_validation.png)

| At 5.8 GHz | Old probes | Corrected openEMS | EMerge |
|---|---:|---:|---:|
| Zc, real part | {line['old_Z_5p8']:.2f} Ω | {line['openems_Z_5p8']:.2f} Ω | {line['emerge_Z_5p8']:.2f} Ω |
| S21 | — | {line['openems_S21_5p8']:.3f} dB | {line['emerge_S21_5p8']:.3f} dB |
| S11 | — | {line['openems_S11_5p8']:.2f} dB | {line['emerge_S11_5p8']:.2f} dB |
| εeff | — | {line['openems_eps_eff_5p8']:.3f} | {line['emerge_eps_eff_5p8']:.3f} |

This is a 24.8365 mm uniform 0.37 mm strip, 0.2104 mm dielectric height,
35 µm PEC copper and bulk εr=4.8. Both models have dielectric loss matched
at 5.8 GHz. The control confirms that the former 80 Ω result was a probe error.

## Coupler comparison — running

The corrected model retains 20 µm cells around combs/bends. Two independent
drives plus the exact 180° rotational symmetry recover all four incident
and outgoing wave vectors. The final matrix is S=B A⁻¹, so unintended
incident waves are accounted for. The comparison plots will be added when
both FDTD runs finish. Log: `Frontend/openems/validation-pipeline.log`.

[Line values](assets/openems_checks/straight_probe_validation.json) · [Material values](assets/openems_checks/material_evaluation.json).
''',encoding='utf-8')
    index_link()


def db(x):return 20*np.log10(np.maximum(abs(x),1e-15))


def save(fig,name):fig.savefig(ASSETS/name,dpi=180);plt.close(fig)


def style(ax,ylabel):
    ax.set(xlabel='Frequency (GHz)',ylabel=ylabel,xlim=(5.3,6.3));ax.grid(alpha=.22)
    ax.axvspan(5.725,5.875,color='gray',alpha=.1);ax.axvline(5.8,color='gray',ls=':',lw=.7)


def line_figures():
    folder=HERE/'results/straight_closed_probe/p1_step0.02'
    w=np.load(folder/'waves.npz');f=w['f']/1e9;i=np.argmin(abs(f-5.8))
    current=np.load(folder/'impedance_probes.npz');net=np.load(folder/'network50.npz')['Smat50']
    fem=np.load(ROOT/'Frontend/emerge/half_wave/results/openems_line_PEC_tand002/reference.npz')
    # Re-read the legacy probes from the SAME simulation. No extra FDTD run.
    fdtd,csx,ports,meta=build(pulse_bandwidth_ghz=3,geometry='line');a=[];b=[];beta=[]
    for port in ports:
        port.ReadUIData(str(folder),w['f']);beta.append(port.beta)
        port.I_filenames=['legacy_'+n for n in port.I_filenames]
        port.CalcPort(str(folder),w['f'],ref_impedance=50);a.append(port.uf_inc);b.append(port.uf_ref)
    old,_=reconstruct(np.array(a)[None],np.array(b)[None],np.array([1,0]))
    fig,axes=plt.subplots(2,2,figsize=(11.5,7.5),constrained_layout=True)
    for n,ls in [(0,'-'),(1,'--')]:
        axes[0,0].plot(f,current['Z_closed'][n].real,ls,color='#0072b2',label='Closed contour' if n==0 else None)
        axes[0,0].plot(f,current['Z_legacy'][n].real,ls,color='#999999',label='Old contour' if n==0 else None)
    axes[0,0].plot(fem['f']/1e9,fem['Z0'][:,0].real,'o-',color='#d55e00',label='EMerge, PEC + lossy FR4')
    for ax,col in [(axes[0,1],1),(axes[1,0],0)]:
        ax.plot(f,db(net[:,col,0]),color='#0072b2',label='openEMS, closed contour')
        ax.plot(f,db(old[:,col,0]),'--',color='#999999',label='Same fields, old contour')
        ax.plot(fem['f']/1e9,db(fem['Smat50'][:,col,0]),'o-',color='#d55e00',label='EMerge, PEC + lossy FR4')
    eps=np.mean([(v.real*299792458/(2*np.pi*w['f']))**2 for v in beta],axis=0)
    feps=np.mean((fem['beta'].real*299792458/(2*np.pi*fem['f'][:,None]))**2,axis=1)
    axes[1,1].plot(f,eps,color='#0072b2',label='openEMS probe propagation')
    axes[1,1].plot(fem['f']/1e9,feps,'o-',color='#d55e00',label='EMerge port propagation')
    axes[1,1].axhline(3.4508105946,color='#009e73',ls=':',label='Measured 90/10 mm at 5.8 GHz')
    axes[1,1].axhline(3.1861474662,color='#999999',ls=':',label='2-D model at bulk εr=4.4')
    axes[1,1].set_ylim(3.10,3.55)
    for ax,ylabel,title in zip(axes.flat,['Line Zc, real part (Ω)','S21 (dB)','S11 (dB)','Effective permittivity εeff'],
                              ['Current contour check','Reconstructed two-port transmission','Reconstructed two-port reflection','Propagation at bulk εr = 4.8']):
        style(ax,ylabel);ax.set_title(title);ax.legend(fontsize=7)
    save(fig,'straight_probe_validation.png')
    j=np.argmin(abs(fem['f']-5.8e9))
    results=dict(openems_Z_5p8=float(current['Z_closed'][:,i].real.mean()),old_Z_5p8=float(current['Z_legacy'][:,i].real.mean()),
        emerge_Z_5p8=float(fem['Z0'][j].real.mean()),openems_S11_5p8=float(db(net[i,0,0])),
        emerge_S11_5p8=float(db(fem['Smat50'][j,0,0])),openems_S21_5p8=float(db(net[i,1,0])),
        emerge_S21_5p8=float(db(fem['Smat50'][j,1,0])),openems_eps_eff_5p8=float(eps[i]),emerge_eps_eff_5p8=float(feps[j]))
    (ASSETS/'straight_probe_validation.json').write_text(json.dumps(results,indent=2)+'\n')
    return results


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--wait',action='store_true');args=parser.parse_args()
    ASSETS.mkdir(parents=True,exist_ok=True);line=line_figures()
    folder=HERE/'results'/CASE
    if not (folder/'validation.json').exists():
        progress_report(line)
        if not args.wait:print('Line/material report saved; awaiting completed four-port coupler');return
        started=time.monotonic()
        while not (folder/'validation.json').exists():
            for meta_path in folder.glob('p*/model.json'):
                try:state=json.loads(meta_path.read_text())
                except json.JSONDecodeError:continue
                if state.get('status') in ['failed','cancelled']:raise RuntimeError(state)
            if time.monotonic()-started>7200:raise TimeoutError('Coupler did not finish in two hours')
            time.sleep(10)
    data=np.load(folder/'network50.npz');f=data['f']/1e9;S=data['Smat50'];i=np.argmin(abs(f-5.8))
    fem=np.load(ROOT/'Frontend/emerge/half_wave/results/comb_er4p8_wave/corvid_11pt.npz')
    femlossless=np.load(ROOT/'Frontend/emerge/half_wave/results/comb_er4p8_pec/corvid_1pt.npz')
    audit=json.loads((folder/'validation.json').read_text());band=(f>=5.725)&(f<=5.875)
    coupled=[2,3,0,1];isolated=[3,2,1,0]
    D=db(S[:,coupled,np.arange(4)])-db(S[:,isolated,np.arange(4)])
    fig,axes=plt.subplots(2,2,figsize=(11.5,7.5),constrained_layout=True)
    for col,ax in enumerate(axes.flat):
        ax.plot(f,db(S[:,col,0]),color='#0072b2',label='openEMS · corrected four-port, PEC')
        ax.plot(fem['f']/1e9,db(fem['Smat50'][:,col,0]),'o--',color='#d55e00',ms=3,label='EMerge · finite Cu, tanδ=0.02')
        ax.plot(femlossless['f']/1e9,db(femlossless['Smat50'][:,col,0]),'s',color='#009e73',ms=5,label='EMerge · PEC, tanδ=0')
        style(ax,f'S{col+1}1 (dB)');ax.set_title(f'Coupler core · S{col+1}1');ax.legend(fontsize=7)
    save(fig,'corrected_coupler_sparameters.png')
    fig,ax=plt.subplots(figsize=(10.5,5),constrained_layout=True)
    # Rotation makes P1/P4 and P2/P3 identical; avoid hiding duplicate curves.
    for port,color,label in [(0,'#0072b2','openEMS P1 / P4'),(1,'#d55e00','openEMS P2 / P3')]:
        ax.plot(f,D[:,port],color=color,lw=1.2,label=label)
    femD=db(fem['Smat50'][:,2,0])-db(fem['Smat50'][:,3,0])
    ax.plot(fem['f']/1e9,femD,'ko--',ms=4,label='EMerge P1 · finite Cu, tanδ=0.02')
    style(ax,'Directivity (dB)');ax.set_title('Corrected full four-port directivity');ax.legend(fontsize=8,ncol=2)
    save(fig,'corrected_coupler_directivity.png')
    j=np.argmin(abs(fem['f']-5.8e9));v=db(S[i,:,0]);ev=db(fem['Smat50'][j,:,0])
    rows='\n'.join(f'| S{p+1}1 | {v[p]:.2f} | {ev[p]:.2f} |' for p in range(4))
    material=json.loads((ASSETS/'material_evaluation.json').read_text())
    runtimes=[json.loads((folder/f'p{p}_step0.02/model.json').read_text())['run_seconds']/60 for p in [1,2]]
    result=dict(line=line,coupler_S1_5p8_dB=v.tolist(),emerge_S1_5p8_dB=ev.tolist(),
                coupler_D_5p8_all_inputs=D[i].tolist(),coupler_D_target_min_all_inputs=D[band].min(axis=0).tolist(),
                emerge_D_5p8=float(femD[j]),run_minutes_P1_P2=runtimes,audit=audit,material=material,
                source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in [folder/'network50.npz',folder/'validation.json',Path(__file__)]})
    (ASSETS/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
    np.savez_compressed(ASSETS/'corrected_network50.npz',f=data['f'],Smat50=S)
    REPORT.write_text(rf'''---
title: OpenEMS Coupler Cross-check
---

# OpenEMS coupler cross-check

**Original comb geometry, εr=4.8, 5.3–6.3 GHz.** This check corrects the native current contours and reconstructs the full 50 Ω four-port matrix before comparing with EMerge. The first run's approximately 19 dB output ratio was provisional; it included incorrect current readout and unintended incident waves.

## 1. Which εr are we using?

**Bulk εr=4.8** in both solvers. This is higher than the original 4.4 assumption. The measured quantity is effective permittivity, because the microstrip field occupies both FR4 and air:

$$\varepsilon_{{\mathrm{{eff}}}}=\left(\frac{{c_0\beta}}{{2\pi f}}\right)^2.$$

![Measured delay mapped to the 2-D material model](assets/openems_checks/material_evaluation.png)

At 5.8 GHz, the latest 90/10 mm pair gives **εeff≈3.451**, corresponding to **bulk εr≈4.82** in the saved 2-D model. The 40/10 pair gives **3.513 → 4.92**. The longer pair is less sensitive to a fixed launch-phase error. We therefore retain **4.8 as the working value**, with roughly 4.8–4.9 indicated by these two extractions. This is a geometry-dependent isotropic model estimate, not an independent absolute material measurement; the direct/reverse plot bands are not confidence intervals.

For the same cross-section, the 2-D model predicts **εeff=3.186 at bulk 4.4** and **3.439 at bulk 4.8**. The material estimate comes from straight-line delay, rather than tuning the coupler's isolation.

For the unchanged comb, the saved current-WavePort FEM predicts **32.13 dB D at εr=4.4** and **25.44 dB at εr=4.8**, both at 5.8 GHz. Thus updating the material already lowers the nominal expectation by about 6.7 dB.

## 2. Current probes: straight-line check

The old native MSL current contour was at z=0, while copper extends from z=0 to +0.035 mm. The corrected closed contour spans **−0.01753 to +0.05250 mm**, with lateral clearance outside both copper edges. Both old and corrected probes record the same fields in one FDTD run.

![Straight-line validation against matched-metal EMerge control](assets/openems_checks/straight_probe_validation.png)

| At 5.8 GHz | Old current contour | Corrected openEMS | EMerge |
|---|---:|---:|---:|
| Inferred line Zc, real part | {line['old_Z_5p8']:.2f} Ω | {line['openems_Z_5p8']:.2f} Ω | {line['emerge_Z_5p8']:.2f} Ω |
| S21 | — | {line['openems_S21_5p8']:.3f} dB | {line['emerge_S21_5p8']:.3f} dB |
| S11 | — | {line['openems_S11_5p8']:.2f} dB | {line['emerge_S11_5p8']:.2f} dB |
| εeff from propagation | — | {line['openems_eps_eff_5p8']:.3f} | {line['emerge_eps_eff_5p8']:.3f} |

This control is a **24.8365 mm uniform 0.37 mm strip**, with 35 µm PEC copper, 0.2104 mm dielectric height and εr=4.8. Both models include dielectric loss; it matches exactly at 5.8 GHz. openEMS uses constant conductivity, EMerge constant tanδ=0.02.

## 3. Remove unintended incident waves before comparing

At every reference plane, record all four incident and outgoing waves. For independent excitations, assemble columns into $A$ and $B$:

$$B=SA,\qquad S=BA^{{-1}}.$$

This accounts for returned waves at the other ports instead of assuming they are zero. The actual copper has verified **180° rotational symmetry** (P1↔P4 and P2↔P3); the grid/materials share it. Drives at P1/P2 and their rotated responses supply the four independent columns. No mirror symmetry about either individual axis is assumed. The largest incident-matrix condition number is **{audit['max_incident_matrix_condition']:.3f}**; reciprocity error is **{audit['max_reciprocity_error']:.3g}** in complex amplitude.

## 4. Corrected coupler versus EMerge

**Both runs completed:** P1 in {runtimes[0]:.1f} minutes and P2 in {runtimes[1]:.1f} minutes.

![Corrected four-port S-parameters](assets/openems_checks/corrected_coupler_sparameters.png)

![Corrected directivity for every input](assets/openems_checks/corrected_coupler_directivity.png)

| At 5.8 GHz, P1 driven | openEMS | EMerge, finite Cu |
|---|---:|---:|
{rows}
| Directivity | {D[i,0]:.2f} dB | {femD[j]:.2f} dB |

Across all driven ports, openEMS gives **{D[i].min():.2f}–{D[i].max():.2f} dB** at 5.8 GHz; the lowest sampled value over 5.725–5.875 GHz is **{D[band].min():.2f} dB**.

**Comparison:** through transmission differs by {abs(v[1]-ev[1]):.2f} dB,
coupling by {abs(v[2]-ev[2]):.2f} dB and isolation by {abs(v[3]-ev[3]):.2f} dB
at 5.8 GHz. openEMS directivity is {femD[j]-D[i,0]:.2f} dB lower. Both models
predict good input matching, but openEMS has its return-loss minimum at a
lower frequency. Its directivity falls across the target band while the FEM
reference rises. Thus the remaining difference involves the cancellation
condition, rather than only a constant attenuation offset.

The original copper outline and dielectric assumption are shared. openEMS uses finite-thickness **PEC**, a constant dielectric conductivity equivalent to tanδ=0.02 at 5.8 GHz, and an extended slab/open absorbing box. The main EMerge reference includes **finite copper conductivity**, constant tanδ=0.02 and its existing finite box. The green EMerge point is fully lossless, including its dielectric. These remaining differences must be retained when judging agreement. Neither FDTD mesh nor outer-box convergence has been established by this check.

## Reproduce

From `Frontend/openems`, run the straight-line model first, then `python -m coupler.validation_pipeline`. The pipeline validates the line before starting the coupler cases. `python -m coupler.validation_report` rebuilds these figures from completed results. Material inference: `python -m coupler.material_evaluation`.

[Numerical comparison and source hashes](assets/openems_checks/comparison.json) · [Corrected complex 50 Ω S-matrix](assets/openems_checks/corrected_network50.npz) · [Material inference](assets/openems_checks/material_evaluation.json). Main method: [[TX Coupler EM Method]]. Earlier measurements: [[Coupler Connector De-embedding]].
''',encoding='utf-8')
    index_link()
    print(json.dumps({k:v for k,v in result.items() if k not in ['material','source_sha256']},indent=2))


if __name__=='__main__':main()
