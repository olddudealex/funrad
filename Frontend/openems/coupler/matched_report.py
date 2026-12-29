"""Compare controlled loss/boundary changes and publish matched references."""
import json,hashlib,shutil
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from .model import HERE,H,ER,TAND,F0
from .material_evaluation import ASSETS,ROOT
from .matched_pipeline import CASE

REPORT=ROOT/'Notes/FunRad/Frontend/Coupler/OpenEMS Coupler Cross-check.md'
EM=ROOT/'Frontend/emerge/half_wave/results'


def db(x):return 20*np.log10(np.maximum(abs(x),1e-15))
def directivity(s):return db(s[:,2,0])-db(s[:,3,0])


def read(path):
    d=np.load(path);return d['f']/1e9,d['Smat50']


def style(ax,ylabel):
    ax.set(xlabel='Frequency (GHz)',ylabel=ylabel,xlim=(5.3,6.3))
    ax.axvspan(5.725,5.875,color='gray',alpha=.10)
    ax.axvline(5.8,color='gray',ls=':',lw=.8);ax.grid(alpha=.22)


def save(fig,name):
    fig.savefig(ASSETS/name,dpi=180);plt.close(fig)


def schematic():
    fig,(ax,bx)=plt.subplots(1,2,figsize=(12,4),constrained_layout=True)
    outline=json.loads((HERE/'copper_outline.json').read_text());L=outline['info']['total_x']
    ax.add_patch(Rectangle((0,-3.435),L,6.87,fill=False,lw=2,color='#333333'))
    for poly in outline['polygons']:
        p=np.array(poly);ax.fill(p[:,0],p[:,1],color='#c57c37')
    for side,x,dx in [('left',-3,3),('right',L,3)]:
        for y in [-1.25,1.25]:
            ax.add_patch(Rectangle((x,y-.925),dx,1.85,facecolor='#e5eff2',edgecolor='#333333',ls='--'))
            ax.plot([x,x+dx],[y,y],color='#c57c37',lw=3)
    ax.text(L/2,2.4,'Same PEC core box in both solvers',ha='center',fontsize=10)
    ax.annotate('Reference planes',xy=(0,1.25),xytext=(2.7,-4.3),arrowprops=dict(arrowstyle='->'),fontsize=10)
    ax.text(-1.5,4.0,'openEMS: guides to PML\nEMerge: WavePorts at dotted planes',ha='left',fontsize=9)
    ax.set(xlim=(-3.5,L+3.5),ylim=(-4.7,5.4),aspect='equal',xlabel='x (mm)',ylabel='y (mm)',title='Plan view: identical core / modal apertures')
    bx.add_patch(Rectangle((-3.435,-H),6.87,H,color='#70ac83',alpha=.6))
    bx.plot([-3.435,3.435],[-H,-H],color='#333333',lw=3)
    bx.plot([-3.435,-3.435,3.435,3.435],[-H,2.5,2.5,-H],color='#333333',lw=2)
    for y in [-.25,.25]:bx.add_patch(Rectangle((y-.185,0),.37,.035,color='#c57c37'))
    bx.text(0,1.7,'PEC lid: z = 2.5 mm',ha='center',fontsize=11)
    bx.text(0,-.8,'FR4: h = 0.2104 mm, εr = 4.8\nPEC copper: t = 0.035 mm',ha='center',fontsize=10)
    bx.set(xlim=(-4,4),ylim=(-1.5,3),aspect='equal',xlabel='y (mm)',ylabel='z (mm)',title='Common transverse boundaries')
    save(fig,'matched_boundaries.png')


def main():
    paths={
        'open_old':HERE/'results/coupler_closed_probe_20um/network50.npz',
        'open_matched':HERE/'results'/CASE/'network50.npz',
        'em_old':EM/'comb_er4p8_wave/corvid_11pt.npz',
        'em_matched':EM/'openems_box_PEC_conductive_FR4/reference.npz'}
    curves={key:read(path) for key,path in paths.items()}
    labels={
        'open_old':('openEMS · previous open box','#0072b2',':'),
        'open_matched':('openEMS · matched PEC box','#aa4499','-'),
        'em_old':('EMerge · previous finite Cu / tanδ','#555555',':'),
        'em_matched':('EMerge · matched PEC box','#009e73','--')}
    for key,file in [('open_matched','matched_openems_network50.npz'),('em_matched','matched_emerge_network50.npz')]:
        f,s=curves[key];np.savez_compressed(ASSETS/file,f=f*1e9,Smat50=s)
    schematic()
    fig,axes=plt.subplots(2,2,figsize=(12,8),constrained_layout=True)
    for col,ax in enumerate(axes.flat):
        for key in ['open_old','em_old','em_matched','open_matched']:
            f,s=curves[key];label,color,ls=labels[key]
            ax.plot(f,db(s[:,col,0]),color=color,ls=ls,lw=1.5,label=label)
        style(ax,f'S{col+1}1 (dB)');ax.set_title(f'Coupler core · S{col+1}1');ax.legend(fontsize=7)
    save(fig,'matched_coupler_sparameters.png')
    fig,(ax,bx)=plt.subplots(1,2,figsize=(12,4.8),constrained_layout=True)
    metrics={}
    for key,(f,s) in curves.items():
        label,color,ls=labels[key];D=directivity(s);i=np.argmin(abs(f-5.8));band=(f>=5.725-1e-8)&(f<=5.875+1e-8)
        # Regression is over the actual target-band samples, never extrapolated.
        slope=np.polyfit(f[band]-5.8,D[band],1)[0]
        ax.plot(f,D,color=color,ls=ls,lw=1.6,label=label)
        bx.plot(f,D,color=color,ls=ls,lw=1.6,label=label)
        metrics[key]=dict(S1_5p8_dB=db(s[i,:,0]).tolist(),D_5p8_dB=float(D[i]),
                          D_min_target_dB=float(D[band].min()),D_slope_dB_per_GHz=float(slope))
    style(ax,'Directivity (dB)');ax.set_title('One change at a time')
    style(bx,'Directivity (dB)');bx.set(xlim=(5.725,5.875),title='Target band: compare the slopes')
    ax.legend(fontsize=7);bx.legend(fontsize=7)
    save(fig,'matched_coupler_directivity.png')
    # Complex leakage relative to the coupled output removes common input phase.
    fig,(ax,bx)=plt.subplots(1,2,figsize=(11,4.5),constrained_layout=True)
    for key,(f,s) in curves.items():
        label,color,ls=labels[key];r=s[:,3,0]/s[:,2,0]
        ax.plot(f,abs(r),color=color,ls=ls,label=label)
        phase=np.unwrap(np.angle(r))*180/np.pi
        phase-=360*np.round(phase[np.argmin(abs(f-5.8))]/360)
        bx.plot(f,phase,color=color,ls=ls,label=label)
    style(ax,'|S41 / S31|');style(bx,'arg(S41 / S31), degrees')
    ax.set_title('Residual leakage fraction');bx.set_title('Relative leakage phase')
    ax.legend(fontsize=7);bx.legend(fontsize=7);save(fig,'matched_leakage.png')
    audit=json.loads((HERE/'results'/CASE/'validation.json').read_text())
    metrics['audit']=audit
    metrics['dielectric_conductivity_S_per_m']=2*np.pi*F0*8.8541878128e-12*ER*TAND
    metrics['source_sha256']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [*paths.values(),Path(__file__)]}
    (ASSETS/'matched_comparison.json').write_text(json.dumps(metrics,indent=2)+'\n')
    a,b=metrics['open_matched'],metrics['em_matched']
    rows='\n'.join(f'| S{j+1}1 | {a["S1_5p8_dB"][j]:.2f} | {b["S1_5p8_dB"][j]:.2f} |' for j in range(4))
    slope_rows='\n'.join(f'| {labels[k][0]} | {metrics[k]["D_5p8_dB"]:.2f} | {metrics[k]["D_slope_dB_per_GHz"]:+.1f} |' for k in curves)
    section=rf'''## 5. Matched losses and boundaries

The earlier comparison mixed an open absorbing box in openEMS with a PEC enclosure in EMerge. This experiment makes the **physical core box, port apertures and loss law the same**:

![Common boundaries and port reference planes](assets/openems_checks/matched_boundaries.png)

| Setting | Both models |
|---|---|
| Core box | x=0…13.113036 mm; y=±3.435 mm; ground z=−0.2104 mm; lid z=2.5 mm |
| Side walls, lid, ground | PEC |
| End faces | PEC except two 1.85 mm wide microstrip apertures at each end |
| Top copper | Original polygons; 35 µm thick PEC |
| Substrate | εr=4.8, σ={metrics['dielectric_conductivity_S_per_m']:.6f} S/m, tanδ(5.8 GHz)=0.020 |
| Reference planes / impedances | Original core ends x=0 and 13.113036 mm; 50 Ω |

EMerge terminates each aperture with a single-mode WavePort. openEMS continues the same aperture as a PEC-walled uniform microstrip guide for 6 mm, ending in PML; voltage/current probes stay at the original core ends. The physical guide cross-sections match; the numerical termination methods remain different. openEMS retains 20 µm cells at the combs and bends; EMerge uses second-order tetrahedra and the existing comb edge refinement. Neither result is rescaled to force agreement.

![Controlled S-parameter comparison](assets/openems_checks/matched_coupler_sparameters.png)

| At 5.8 GHz, P1 driven | openEMS, matched | EMerge, matched |
|---|---:|---:|
{rows}
| Directivity | {a['D_5p8_dB']:.2f} dB | {b['D_5p8_dB']:.2f} dB |

![Effect on directivity and its target-band slope](assets/openems_checks/matched_coupler_directivity.png)

The dotted openEMS curve changes **only the boundaries** relative to the solid openEMS curve. The dotted EMerge curve changes **only the copper/dielectric loss model** relative to the dashed EMerge curve. This separates these two explanations without changing the comb geometry.

| Model | D at 5.8 GHz, dB | Fitted slope across 5.725–5.875 GHz, dB/GHz |
|---|---:|---:|
{slope_rows}

The slope is a straight-line fit to each simulation's samples within the target band. Positive means directivity rises with frequency; negative means it falls.

![Magnitude and phase of isolation relative to coupling](assets/openems_checks/matched_leakage.png)

For input P1, define the residual leakage ratio

$$r(f)=\frac{{S_{{41}}}}{{S_{{31}}}},\qquad D(f)=-20\log_{{10}}|r(f)|.$$

This compares isolation relative to coupling, including their relative phase. A through-loss agreement alone does not establish agreement in this small cancellation residual.

[Matched numerical results and hashes](assets/openems_checks/matched_comparison.json) · [openEMS complex S](assets/openems_checks/matched_openems_network50.npz) · [EMerge complex S](assets/openems_checks/matched_emerge_network50.npz).

The matched references are also overlaid on the [measurement comparison](Archive/Coupler%20Measurement%20Comparison.md) and [December H/V extraction plots](Coupler%20Connector%20De-embedding.md#3-results). These are **core** predictions; measured connector-plane curves still include the physical feeds and launches. The measured-data fits are unchanged.

Reproduce: `python -m half_wave.openems_box_reference` in `Frontend/emerge`; `python -m coupler.matched_pipeline` then `python -m coupler.matched_report` in `Frontend/openems`.

'''
    note=REPORT.read_text(encoding='utf-8')
    if '## 5. Matched losses' in note:
        start=note.index('## 5. Matched losses');end=note.index('## Reproduce',start);note=note[:start]+section+note[end:]
    else:note=note.replace('## Reproduce',section+'## Reproduce')
    REPORT.write_text(note,encoding='utf-8')
    print(json.dumps({k:v for k,v in metrics.items() if k!='source_sha256'},indent=2))


if __name__=='__main__':main()
