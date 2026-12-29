"""Audit the passive study; archive its note without editing the main report."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from . import coupler_deembed as m
from . import coupler_passive as p


def D(rows):return m.db(rows[:,2])-m.db(rows[:,3])


def main():
    cases=[dict(np.load(p.OUT/f'case_{j}.npz')) for j in range(4)]
    f=cases[0]['f'];i=int(np.argmin(abs(f-5.8)));band=(f>=5.725-1e-8)&(f<=5.875+1e-8)
    labels=['10+40+90 mm','10+90 mm','10+40 mm','40+90 mm']
    colors=['#0072b2','#d55e00','#009e73','#aa4499']
    summary={};rows=[]
    for j,d in enumerate(cases):
        assert np.array_equal(d['f'],f)
        assert np.all(d['launch_success']) and np.all(d['core_success'])
        assert max(d['launch_sigma'].max(),d['core_sigma'].max())<=1+1e-10
        rebuilt=np.array([m.core_matrix(*row[:4]) for row in d['core_rows']])
        launch_matrices=np.array([[[a,np.sqrt(t)],[np.sqrt(t),b]] for a,b,t in d['launch_terms'][:,:3]])
        np.testing.assert_allclose(np.linalg.svd(rebuilt,compute_uv=False)[:,0],d['core_sigma'],atol=1e-12)
        np.testing.assert_allclose(np.linalg.svd(launch_matrices,compute_uv=False)[:,0],d['launch_sigma'],atol=1e-12)
        assert np.all(d['launch_terms'][:,3].real>=0)
        assert np.max(abs(d['launch_terms'][:,4]))<=1+1e-10
        assert np.max(abs(d['core_rows'][:,4]))<=1+1e-10
        dc=D(d['core_rows']);du=D(d['control_rows'])
        summary[labels[j]]=dict(D_5p8=float(dc[i]),D_band_min=float(dc[band].min()),D_band_max=float(dc[band].max()),
            control_D_5p8=float(du[i]),core_rms_5p8=float(d['core_rms'][i]),
            control_rms_5p8=float(d['control_rms'][i]),launch_rms_5p8=float(d['launch_rms'][i]),
            control_launch_rms_5p8=float(d['control_launch_rms'][i]),
            max_launch_sigma=float(d['launch_sigma'].max()),max_core_sigma=float(d['core_sigma'].max()))
        rows.append(f"| {labels[j]} | {du[i]:.2f} | {dc[i]:.2f} | {dc[band].min():.2f} | {d['core_rms'][i]:.5f} |")
    fig,axes=plt.subplots(1,2,figsize=(12,4.7),constrained_layout=True)
    for label,color,d in zip(labels,colors,cases):
        axes[0].plot(f,D(d['core_rows']),'.-',ms=3,color=color,label=label)
        axes[1].plot(f,d['core_rms'],'.-',ms=3,color=color,label=label)
    axes[0].plot(f,D(cases[0]['control_rows']),'k--',lw=1,label='Unconstrained nominal control')
    axes[1].plot(f,cases[0]['control_rms'],'k--',lw=1,label='Unconstrained nominal control')
    for ax in axes:
        ax.set(xlim=(5.725,5.875),xlabel='Frequency (GHz)');ax.grid(alpha=.25);ax.legend(fontsize=7)
    axes[0].set(ylabel='Directivity (dB)',ylim=(10,22),title='Passive launch + passive core: four measured-line fits')
    axes[1].set(ylabel='Complex-data RMS (linear)',title='Cost of enforcing passivity: measurement agreement')
    fig.savefig(p.OUT/'directivity_and_residual.png',dpi=180);plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(12,4.5),constrained_layout=True)
    for label,color,d in zip(labels,colors,cases):
        axes[0].plot(f,d['launch_sigma'],color=color,label=label)
        axes[1].plot(f,d['core_sigma'],color=color,label=label)
    for ax,title in zip(axes,['Launch: maximum singular value','Core: maximum singular value']):
        ax.axhline(1,color='black',ls='--',lw=1,label='Passivity limit')
        ax.set(xlabel='Frequency (GHz)',ylabel='Maximum singular value',title=title,ylim=(.85,1.015))
        ax.grid(alpha=.25);ax.legend(fontsize=7)
    fig.savefig(p.OUT/'passivity_audit.png',dpi=180);plt.close(fig)
    nominal=cases[0];extra={}
    fig,axes=plt.subplots(1,2,figsize=(12,4.7),constrained_layout=True)
    options=[('core','Nominal 25.824 mm','#0072b2'),('shorter_2p3mm','Feed shorter by 2.3 mm','#009e73'),
             ('longer_2p3mm','Feed longer by 2.3 mm','#d55e00'),
             ('reflection_only_minus60','Reflection-only −60°','#aa4499')]
    lengthrows=[]
    for key,label,color in options:
        assert np.all(nominal[key+'_success'])
        assert nominal[key+'_sigma'].max()<=1+1e-10
        dd=D(nominal[key+'_rows']);rms=nominal[key+'_rms']
        axes[0].plot(f,dd,'.-',color=color,ms=3,label=label)
        axes[1].plot(f,rms,'.-',color=color,ms=3,label=label)
        extra[key]=dict(D_5p8=float(dd[i]),D_band_min=float(dd[band].min()),core_rms_5p8=float(rms[i]))
        lengthrows.append(f'| {label} | {dd[i]:.2f} | {rms[i]:.5f} |')
    for ax in axes:
        ax.set(xlim=(5.725,5.875),xlabel='Frequency (GHz)');ax.grid(alpha=.25);ax.legend(fontsize=7)
    axes[0].set(ylabel='Directivity (dB)',title='Consistent feed-length change versus reflection-only rotation')
    axes[1].set(ylabel='Complex-data RMS (linear)',title='All cases use the same coupler recordings')
    fig.savefig(p.OUT/'length_and_phase.png',dpi=180);plt.close(fig)
    fixture_sigma=nominal['reflection_only_minus60_fixture_sigma']
    assert fixture_sigma.max()<=1+1e-10, 'Reflection-only fixture is not passive everywhere; do not call it admissible'
    summary['phase_and_length']=extra
    summary['reflection_only_max_fixture_sigma']=float(fixture_sigma.max())
    summary['frequency_points']=len(f);summary['target_band_points']=int(band.sum())
    summary['pointwise_passivity_only']=True;summary['causality_enforced']=False
    summary['provenance']={str(file.relative_to(m.ROOT)):m.sha(file) for file in
        [Path(__file__),Path(p.__file__),m.HERE/'reports/coupler_passive_finish.py']}
    (p.OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    # Exact reference-plane identity is distinct from constrained re-optimisation.
    roundtrip=[]
    q=np.exp(-1j*np.pi/3);term=nominal['launch_terms'];x2=np.exp(-2*term[:,3]*m.FEED)
    for k in range(len(f)):
        total=m.embed(m.core_matrix(*nominal['core_rows'][k,:4]),term[k,0],term[k,1]*x2[k],term[k,2]*x2[k])
        shifted=m.embed(m.core_matrix(*nominal['physical_phase_extension_rows'][k,:4]),term[k,0],term[k,1]*x2[k]*q,term[k,2]*x2[k]*q)
        roundtrip.append(np.max(abs(total-shifted)))
    assert max(roundtrip)<1e-12
    assert np.max(abs(D(nominal['physical_phase_extension_rows'])-D(nominal['core_rows'])))<1e-10
    beta=nominal['launch_terms'][i,3].imag
    equivalent=1000*np.pi/(6*beta)
    section=rf'''## 6. Passivity-constrained results

This rerun constrains the launches and core so they cannot generate power. It also requires nonnegative line attenuation and a passive receiver. It uses **{len(f)} existing frequency samples**, including **{int(band.sum())} points in 5.725–5.875 GHz**. No new measurements or FEM simulations were used.

![Directivity and measurement agreement with passive models](assets/deembedding/passive/directivity_and_residual.png)

| Launch fit | Unconstrained control D, 5.8 GHz | Passive D, 5.8 GHz | Passive minimum D, 150 MHz | Passive data RMS, 5.8 GHz |
|---|---:|---:|---:|---:|
{chr(10).join(rows)}

The nominal passive fit gives **{summary[labels[0]]['D_5p8']:.1f} dB at 5.8 GHz** and **{summary[labels[0]]['D_band_min']:.1f}–{summary[labels[0]]['D_band_max']:.1f} dB across the target band**. Its data residual rises from **{nominal['control_rms'][i]:.5f} to {nominal['core_rms'][i]:.5f}**: enforcing passivity worsens agreement with the measurements. The control uses the same frequencies and no smoothing, so it differs slightly from the earlier smoothed tables.

All retained launch/core fits pass the passivity check at every fitted frequency. This removes impossible power gain, but does **not** make the extraction unique or establish broadband causality. The symmetry, reference-impedance and calibration-load assumptions remain.

[Audited results](assets/deembedding/passive/summary.json) · [Inputs and hashes](assets/deembedding/passive/inputs.json). Reproduce with `python -m reports.coupler_passive`, then `python -m reports.coupler_passive_finish`, then `python -m reports.coupler_passive_report`.

'''
    # The user requested that this study remain outside the main report.
    archive=m.CACHE/'passive_study_note.md'
    archive.parent.mkdir(parents=True,exist_ok=True)
    archive.write_text(section,encoding='utf-8')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
