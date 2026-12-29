"""Update the half-wave design page with the measured setup's no-lid model."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE=Path(__file__).parent
ROOT=HERE.parents[2]
REPORT=ROOT/'Notes/FunRad/Frontend/Coupler/Archive/Half-wave Coupler Design full version.md'
ASSETS=REPORT.parent.parent/'assets/half_wave'


def db(s):return 20*np.log10(np.maximum(abs(s),1e-15))


def main():
    new=np.load(HERE/'results/halfwave_unshielded_finiteCu/reference.npz')
    old=np.load(HERE/'results/wide_wave_p5p0/corvid_11pt.npz')
    f=new['f']/1e9;s=new['Smat50'];v=db(s[:,:,0]);D=v[:,3]-v[:,2];i=np.argmin(abs(f-5.8))
    fig,axes=plt.subplots(2,2,figsize=(11,7),constrained_layout=True)
    for col,ax in enumerate(axes.flat):
        ax.plot(f,v[:,col],'o-',color='#009e73',ms=3,label='EMerge · no lid, finite Cu')
        ax.plot(old['f']/1e9,db(old['Smat50'][:,col,0]),'s:',color='#555555',ms=3,label='EMerge · historical 2.5 mm PEC lid')
        ax.set(xlabel='Frequency (GHz)',ylabel=f'S{col+1}1 (dB)',title=f'Half-wave S{col+1}1')
        ax.grid(alpha=.22);ax.legend(fontsize=8)
    fig.savefig(ASSETS/'unshielded_sparameters.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4.6),constrained_layout=True)
    ax.plot(f,D,'o-',color='#009e73',ms=3,label='EMerge · no lid, finite Cu')
    ax.plot(old['f']/1e9,db(old['Smat50'][:,3,0])-db(old['Smat50'][:,2,0]),'s:',color='#555555',ms=3,label='EMerge · historical 2.5 mm PEC lid')
    ax.set(xlabel='Frequency (GHz)',ylabel='Forward directivity S41 − S31 (dB)',title='Half-wave: remove the assumed lid')
    ax.grid(alpha=.22);ax.legend(fontsize=8);fig.savefig(ASSETS/'unshielded_directivity.png',dpi=180);plt.close(fig)
    metrics=dict(D_5p8_dB=float(D[i]),D_min_dB=float(D.min()),D_max_dB=float(D.max()),S1_5p8_dB=v[i].tolist(),
                 S1_min_dB=v.min(axis=0).tolist(),S1_max_dB=v.max(axis=0).tolist(),
                 source='Frontend/emerge/half_wave/results/halfwave_unshielded_finiteCu/reference.npz')
    (ASSETS/'unshielded_metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
    np.savez_compressed(ASSETS/'unshielded_network50.npz',f=new['f'],Smat50=s)
    rows='\n'.join(f'| S{j+1}1 | {v[i,j]:.2f} |' for j in range(4))
    section=f'''## Unshielded update — current measurement environment

**No metal lid or side walls are present.** The top and lateral air boundaries are absorbing, 8 mm above/beside the PCB centre. The copper shape, εr=4.8 and copper conductivity 5.8×10⁷ S/m are retained; the substrate/ground domain is widened to 16 mm. The dielectric uses constant conductivity equivalent to tanδ=0.020 at 5.8 GHz. Four 5.0-mm WavePorts are retained at 6-mm feed spacing; their 2.5-mm height is a numerical aperture, not a metal cover. The field basis remains second order. This boundary check directly solves **5.725, 5.8 and 5.875 GHz**.

![Half-wave no-lid S-parameters](assets/half_wave/unshielded_sparameters.png)

![Half-wave no-lid directivity](assets/half_wave/unshielded_directivity.png)

| At 5.8 GHz | No-lid EMerge, dB |
|---|---:|
{rows}
| Directivity S41 − S31 | {D[i]:.2f} |

At these three directly solved frequencies the no-lid design gives **{D.min():.1f}–{D.max():.1f} dB forward directivity** and **{v[:,3].min():.2f}…{v[:,3].max():.2f} dB coupling**. Here **P4 is coupled and P3 isolated**, as in the original half-wave design. The comb's physical port numbering is different; see [[OpenEMS Coupler Cross-check]].

The old boxed curves below are design history. They no longer represent the unshielded measurement setup. A future shield should use its actual height and wall positions, rather than assuming a 2.5-mm lid or treating every taller cover as negligible.

[Numerical summary](assets/half_wave/unshielded_metrics.json) · [Complex 50 Ω S](assets/half_wave/unshielded_network50.npz). Reproduce with `python -m half_wave.openems_open_reference --half-wave --solver corvid --abc-order 1`, then `python -m half_wave.unshielded_update`.

'''
    note=REPORT.read_text(encoding='utf-8')
    start=note.index('**FR-4 / 7628,');end=note.index('## 1. Material assumption',start)
    note=note[:start]+f'''**FR-4 / 7628, εr=4.8, 5.725–5.875 GHz.** The three directly solved **no-lid** frequencies give **{D.min():.1f}–{D.max():.1f} dB forward directivity**, **{v[:,3].min():.2f}…{v[:,3].max():.2f} dB coupling**, and **{v[:,1].min():.2f}…{v[:,1].max():.2f} dB through transmission** in the updated EMerge model. All four ports are referenced to **50 Ω**.

'''+section+'The earlier figures in sections 1–8 used a 2.5 mm PEC lid and remain as design history.\n\n'+note[end:]
    REPORT.write_text(note,encoding='utf-8');print(json.dumps(metrics,indent=2))


if __name__=='__main__':main()
