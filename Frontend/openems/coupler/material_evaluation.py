"""Translate measured line delay to an isotropic bulk-er estimate using saved 2D results."""
import json,hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[3]
ASSETS=ROOT/'Notes/FunRad/Frontend/Coupler/assets/openems_checks'


def main():
    ASSETS.mkdir(parents=True,exist_ok=True)
    source=ROOT/'Frontend/emerge/half_wave/material_screen.json'
    measured=ROOT/'Notes/FunRad/Frontend/Coupler/assets/deembedding/remeasurements_2026_12_13/metrics.json'
    models=json.loads(source.read_text())['single_line'];data=json.loads(measured.read_text())['propagation']
    er=np.array([r['er'] for r in models]);ee=np.array([r['eps_eff'] for r in models])
    fig,ax=plt.subplots(figsize=(10.5,5.6),constrained_layout=True)
    ax.plot(er,ee,'o-',color='#333333',lw=1.6,label='Saved 2-D model, W=0.37 mm / h=0.2104 mm / Cu=35 µm')
    inferred={}
    for pair,color,ytext in [('90','#009e73',3.405),('40','#d55e00',3.555)]:
        values=np.array([v['eps_eff_5p8'] for v in data[pair].values()]);mean=float(values.mean())
        bulk=np.interp(values,ee,er);estimate=float(np.interp(mean,ee,er))
        inferred[pair]=dict(eps_eff_mean=mean,eps_eff_direct_reverse=values.tolist(),
                           bulk_er_interpolated=estimate,bulk_er_direct_reverse=bulk.tolist())
        ax.axhspan(values.min(),values.max(),color=color,alpha=.16)
        ax.axhline(mean,color=color,lw=1,ls='--',label=f'Measured {pair}/10 mm, εeff={mean:.3f}')
        ax.plot(estimate,mean,'*',color=color,ms=15,markeredgecolor='black',markeredgewidth=.4)
        ax.annotate(f'{pair}/10 mm → bulk εr ≈ {estimate:.2f}',xy=(estimate,mean),xytext=(4.53,ytext),
                    arrowprops=dict(arrowstyle='->',color=color),fontsize=11,color=color)
    ax.axvline(4.4,color='#b23b3b',ls=':',label='Initial bulk assumption: 4.4')
    ax.axvline(4.8,color='#0072b2',ls=':',label='Current working bulk assumption: 4.8')
    ax.set(xlabel='Bulk εr used by the 2-D cross-section model',ylabel='Effective permittivity εeff',
           xlim=(4.3,5.08),ylim=(3.10,3.63),title='Coupon phase delay supports bulk εr around 4.8–4.9 at 5.8 GHz')
    ax.grid(alpha=.22);ax.legend(fontsize=8,loc='lower right')
    fig.savefig(ASSETS/'material_evaluation.png',dpi=180);plt.close(fig)
    result=dict(simulation_bulk_er=4.8,original_bulk_er=4.4,model=models,measurements=inferred,
        interpretation='Inferred isotropic model value; not an independent absolute material measurement. Direct/reverse bands are repeated measurements, not confidence intervals.',
        source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [source,measured,Path(__file__)]})
    (ASSETS/'material_evaluation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(inferred,indent=2))


if __name__=='__main__':main()
