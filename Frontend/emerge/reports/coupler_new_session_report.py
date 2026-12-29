"""Figures and numbers for the fully named December H/V session. No FEM solve.

Detailed plots used by the archived long note. The current note uses
coupler_core and coupler_core_figures.
"""
import json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .coupler_new_session import SOURCE,DEST,observe,load,db
from .coupler_deembed import FEM48,ROOT,read_s4p
from .coupler_new_fixture import predict,SUBSETS
from coupon_10mm.report_line_parameters import smith_grid
from .coupler_solver_comparison import add_matched

COLORS=['#0072b2','#d55e00','#56b4e9','#8c7c24']
COUPLED=np.array([2,3,0,1]);ISOLATED=np.array([3,2,1,0]);THROUGH=np.array([1,0,3,2])


def directivity(s):
    return db(s[:,COUPLED,np.arange(4)])-db(s[:,ISOLATED,np.arange(4)])


def raw(y,c,outputs):
    ids=[next(j for j,(src,rx,_,_) in enumerate(c[:12]) if src==p and rx==outputs[p]) for p in range(4)]
    return y[:,ids,1]


def style(ax,ylabel):
    ax.set(xlabel='Frequency (GHz)',ylabel=ylabel,xlim=(5.3,6.3))
    ax.axvspan(5.725,5.875,color='gray',alpha=.1);ax.axvline(5.8,color='gray',ls=':',lw=.8)
    ax.grid(alpha=.22)


def save(fig,name):
    fig.savefig(DEST/name,dpi=170);plt.close(fig)


def main():
    z={b:dict(np.load(DEST/f'{b}_network.npz')) for b in ['H','V']}
    f=z['H']['f'];i=np.argmin(abs(f-5.8));band=(f>=5.725)&(f<=5.875)
    assert len(f)==1001 and np.array_equal(f,z['V']['f'])
    a=load(SOURCE/'S11-load-A.s1p')[1][:,0];b=load(SOURCE/'S11-load-B.s1p')[1][:,0]
    femf,fems=read_s4p(FEM48);femD=db(fems[:,2,0])-db(fems[:,3,0])
    metrics={};plotdata={}
    for board,n in z.items():
        y=n['observations'];c=n['configs'];D=db(raw(y,c,COUPLED))-db(raw(y,c,ISOLATED));N=n['all_S'];dn=directivity(N)
        assert n['all_success'].all() and (n['all_rank']==22).all()
        prediction=np.array([observe(s,g,c,a[k],b[k]) for k,(s,g) in enumerate(zip(n['holdout_S'],n['holdout_gr']))])
        error=prediction-y
        swaps=db(y[:,12:,1])-db(y[:,[4,5,6,7],1])
        reciprocity=db(y[:,np.arange(0,12,2),1])-db(y[:,np.arange(1,12,2),1])
        phase=np.angle(y[:,np.arange(0,12,2),1]/y[:,np.arange(1,12,2),1],deg=True)
        sigma=np.linalg.svd(N,compute_uv=False)[:,0]
        held_db=db(prediction[:,12:,1])-db(y[:,12:,1]);held_phase=np.angle(prediction[:,12:,1]/y[:,12:,1],deg=True)
        allpred=np.array([observe(s,g,c,a[k],b[k]) for k,(s,g) in enumerate(zip(N,n['all_gr']))])
        delta=allpred-y
        # RMS of a complex phasor magnitude; distinct from least_squares' RMS
        # of individual real/imaginary components stored in the network archive.
        mr=dict(raw_D_5p8=D[i].tolist(),corrected_connector_D_5p8=dn[i].tolist(),
            raw_D_target_min_per_input=D[band].min(axis=0).tolist(),
            corrected_D_target_min_per_input=dn[band].min(axis=0).tolist(),
            through_5p8=db(raw(y,c,THROUGH)[i]).tolist(),coupling_5p8=db(raw(y,c,COUPLED)[i]).tolist(),
            isolation_5p8=db(raw(y,c,ISOLATED)[i]).tolist(),
            corrected_coupling_5p8=db(N[i,COUPLED,np.arange(4)]).tolist(),
            corrected_isolation_5p8=db(N[i,ISOLATED,np.arange(4)]).tolist(),
            swap_isolation_change_5p8=swaps[i].tolist(),swap_max_abs_target=float(abs(swaps[band]).max()),
            reciprocity_max_abs_target_dB=float(abs(reciprocity[band]).max()),
            reciprocity_phase_max_abs_target_deg=float(abs(phase[band]).max()),
            holdout_S21_max_abs_target_dB=float(abs(held_db[band]).max()),
            holdout_S21_median_abs_target_dB=float(np.median(abs(held_db[band]))),
            holdout_S21_max_abs_target_phase_deg=float(abs(held_phase[band]).max()),
            holdout_S11_complex_rms_target=float(np.sqrt(np.mean(abs(error[band,12:,0])**2))),
            all_S11_complex_rms_target=float(np.sqrt(np.mean(abs(delta[band,:,0])**2))),
            all_S21_complex_rms_target=float(np.sqrt(np.mean(abs(delta[band,:,1])**2))),
            receiver_5p8=[n['all_gr'][i].real,n['all_gr'][i].imag],
            receiver_S11_5p8_dB=float(db(n['all_gr'][i])),
            network_sigma_max_target=float(sigma[band].max()),network_sigma_max_fullband=float(sigma.max()),
            Aideal_D_change_max_target_dB=float(abs(directivity(n['Aideal_S'])[band]-dn[band]).max()),
            matched_receiver_D_5p8=directivity(n['receiver_matched_S'])[i].tolist(),
            condition_max=float(n['all_condition'].max()),all_converged=bool(n['all_success'].all()))
        metrics[board]=mr;plotdata[board]=dict(D=D,dn=dn,swaps=swaps,reciprocity=reciprocity,phase=phase,held_db=held_db)

    fig,axes=plt.subplots(2,3,figsize=(13,7),sharex=True,constrained_layout=True)
    for row,(board,n) in enumerate(z.items()):
        for col,(ports,title) in enumerate([(THROUGH,'Through'),(COUPLED,'Coupled'),(ISOLATED,'Isolated')]):
            ax=axes[row,col];traces=db(raw(n['observations'],n['configs'],ports))
            for p,color in enumerate(COLORS):ax.plot(f,traces[:,p],color=color,lw=1,label=f'Input P{p+1}')
            style(ax,'Measured transmission (dB)');ax.set_title(f'{board} · {title}');ax.legend(fontsize=7,ncol=2)
    save(fig,'transmissions.png')

    fig,axes=plt.subplots(2,2,figsize=(12,8),sharex=True,constrained_layout=True)
    for col,(board,n) in enumerate(z.items()):
        for row,(D,title) in enumerate([(plotdata[board]['D'],'Raw ratios'),(plotdata[board]['dn'],'Load/receiver corrected, connector planes')]):
            ax=axes[row,col]
            for p,color in enumerate(COLORS):ax.plot(f,D[:,p],color=color,lw=1,label=f'Input P{p+1}')
            ax.plot(femf,femD,'k:',lw=1.3,label='EMerge · finite Cu, 2.5 mm lid')
            add_matched(ax)
            style(ax,'Directivity (dB)');ax.set(ylim=(0,32),title=f'{board} · {title}');ax.legend(fontsize=7,ncol=2)
    save(fig,'directivity.png')

    fig,axes=plt.subplots(2,2,figsize=(11,9),constrained_layout=True)
    for col,(board,n) in enumerate(z.items()):
        y=n['observations'];c=n['configs'];s=n['all_S']
        for p,color in enumerate(COLORS):
            j=next(j for j,(src,rx,_,_) in enumerate(c[:12]) if src==p and rx==THROUGH[p])
            axes[0,col].plot(f,db(s[:,p,p]),color=color,lw=1,label=f'P{p+1}')
            axes[0,col].plot(f,db(y[:,j,0]),'--',color=color,lw=.65,alpha=.6)
        style(axes[0,col],'Reflection (dB)');axes[0,col].set_title(f'{board} · solid: corrected; dashed: through receiver attached')
        axes[0,col].legend(fontsize=8,ncol=4)
        ax=axes[1,col];smith_grid(ax,zoom=True);ax.set(xlim=(-.5,.5),ylim=(-.5,.5))
        for p,color in enumerate(COLORS):
            g=s[:,p,p];ax.plot(g.real,g.imag,color=color,lw=.9,label=f'P{p+1}')
            ax.plot(g[i].real,g[i].imag,'*',color=color,ms=11,markeredgecolor='black',markeredgewidth=.5)
        ax.set_title(f'{board} · connector reflections; stars: 5.8 GHz');ax.legend(fontsize=8,ncol=4)
    save(fig,'reflections.png')

    fig,axes=plt.subplots(2,2,figsize=(12,7),sharex=True,constrained_layout=True)
    pairs=['1→4','4→1','2→3','3→2']
    for col,board in enumerate(z):
        for j,color in enumerate(COLORS):axes[0,col].plot(f,plotdata[board]['swaps'][:,j],color=color,lw=.9,label=pairs[j])
        for j,label in enumerate(['1↔2','1↔3','1↔4','2↔3','2↔4','3↔4']):
            axes[1,col].plot(f,plotdata[board]['reciprocity'][:,j],lw=.8,label=label)
        for row,title,ylabel in [(0,'Effect of swapping A/B','Isolated S21 change (dB)'),(1,'Forward minus reverse','Transmission difference (dB)')]:
            ax=axes[row,col];style(ax,ylabel);ax.set_title(f'{board} · {title}');ax.axhline(0,color='black',lw=.6)
            ax.legend(fontsize=7,ncol=3)
    save(fig,'connection_checks.png')

    fig,axes=plt.subplots(1,2,figsize=(12,4),sharex=True,constrained_layout=True)
    for ax,board in zip(axes,z):
        for j,color in enumerate(COLORS):ax.plot(f,plotdata[board]['held_db'][:,j],color=color,lw=.9,label=pairs[j])
        style(ax,'Predicted − measured isolation (dB)');ax.set_title(f'{board} · Four load-swapped files held out')
        ax.axhline(0,color='black',lw=.6);ax.legend(fontsize=8,ncol=2)
    save(fig,'holdout.png')

    # Keep measured-line residuals beside the conditional core extraction.
    q=dict(np.load(DEST/'line_fixture_diagnostic.npz'));ff=q['f'];idx=q['indices']
    fig,axes=plt.subplots(2,3,figsize=(13,7),sharex=True,constrained_layout=True)
    for col,length in enumerate([10,40,90]):
        predictions=np.array([predict(p,np.array([(length+4.8)/1000]),a[k])[0] for p,k in zip(q['all_params'],idx)])
        for d,ls in [('direct','-'),('reverse','--')]:
            _,s=load(SOURCE/f'H_Line{length}mm_{d}.s2p');_,r=load(SOURCE/f'H_Line{length}mm_{d}_termA.s1p')
            axes[0,col].plot(f,db(s[:,1]),ls,lw=.8,label=d)
            axes[1,col].plot(f,db(r[:,0]),ls,lw=.8,label=d)
        for row,k in [(0,1),(1,2)]:
            axes[row,col].plot(ff,db(predictions[:,k]),'k:',lw=1.8,label='Shared-launch fit')
            style(axes[row,col],'S21 (dB)' if row==0 else 'S11 with A (dB)')
            axes[row,col].set_title(f'H {length} mm');axes[row,col].legend(fontsize=8)
    save(fig,'line_model_check.png')

    labels={'all':'10+40+90 mm','10_90':'10+90 mm','10_40':'10+40 mm','40_90':'40+90 mm'}
    lineinfo=json.loads((DEST/'line_fixture_diagnostic.json').read_text())
    j58=np.argmin(abs(ff-5.8));coremetrics={}
    fig,axes=plt.subplots(1,2,figsize=(12,4.6),sharex=True,constrained_layout=True)
    for ax,board in zip(axes,['H','V']):
        coremetrics[board]={}
        for color,name in zip(COLORS,SUBSETS):
            s=q[f'{name}_{board}_core'];D=directivity(s)
            ax.plot(ff,D[:,0],color=color,lw=1.5 if name=='all' else .9,label=labels[name])
            coremetrics[board][name]=dict(D_5p8_all_inputs=D[j58].tolist(),
                core_sigma_5p8=float(np.linalg.svd(s[j58],compute_uv=False)[0]))
        ax.plot(femf,femD,'k:',lw=1.3,label='EMerge · finite Cu, 2.5 mm lid')
        add_matched(ax)
        style(ax,'Estimated core D at P1 (dB)');ax.set(title=f'{board} · common-launch de-embedding, input P1',ylim=(0,32))
        ax.legend(fontsize=8,ncol=2)
    save(fig,'core_directivity_common_launch.png')

    fig,axes=plt.subplots(2,2,figsize=(12,8),sharex=True,constrained_layout=True)
    for col,ax in enumerate(axes.flat):
        for board,color in [('H','#0072b2'),('V','#d55e00')]:
            values=np.array([db(q[f'{name}_{board}_core'][:,col,0]) for name in SUBSETS])
            ax.fill_between(ff,values.min(axis=0),values.max(axis=0),color=color,alpha=.16,
                            label=f'{board}: range over 4 line subsets')
            ax.plot(ff,values[0],color=color,lw=1.2,label=f'{board}: 10+40+90 mm')
        ax.plot(femf,db(fems[:,col,0]),'k:',lw=1.3,label='EMerge · finite Cu, 2.5 mm lid')
        add_matched(ax,col=col)
        style(ax,f'S{col+1}1 (dB)');ax.set_title(f'Estimated core S{col+1}1 · input P1');ax.legend(fontsize=7)
    save(fig,'core_sparams_common_launch.png')

    fig,axes=plt.subplots(1,2,figsize=(12,4.2),sharex=True,constrained_layout=True)
    for color,name in zip(COLORS,SUBSETS):
        axes[0].plot(ff,q[name+'_launch_S21_dB'],color=color,label=labels[name])
        axes[1].plot(ff,db(q[name+'_launch_sigma']),color=color,label=labels[name])
    for ax,title in zip(axes,['One-way launch S21','Worst-case total gain, both ports driven']):
        style(ax,'Gain (dB)');ax.set_title(title);ax.axhline(0,color='black',lw=.8);ax.legend(fontsize=8,ncol=2)
    save(fig,'launch_gain.png')
    metrics['conditional_core']=dict(shared_launch=True,per_connector_fit=False,
        reference='Model track reference assumed close to 50 ohms; not independently measured',
        line_fit_points=len(ff),per_board=coremetrics,
        launch_gain_5p8={name:{key:lineinfo[name][key] for key in ['launch_S21_5p8_dB','launch_worst_case_gain_5p8_dB','launch_single_drive_total_5p8_dB']} for name in SUBSETS})

    metrics['method']=dict(frequencies=1001,range_GHz=[5.3,6.3],target_GHz=[5.725,5.875],
        unknowns_real_per_frequency=22,observations_complex_per_frequency=32,
        fit='Reciprocal arbitrary connector-plane 4-port and bounded receiver reflection; no mirror symmetry or passivity constraint',
        termination_assumption='Measured complex A/B; complete A was LOAD calibration reference; absolute A match not established',
        residual='Equal weights on real/imaginary S11/S21 phasors; not dB residuals',
        holdout='Fit first 12 files, predict last 4 without refitting',
        calibration='Source incident-wave normalization assumed corrected by VNA calibration',
        main_coupler_files=32,missing_planned_files=[],
        no_old_coupler_data=True,no_new_FEM=True)
    metrics['FEM_core_5p8_D']=float(np.interp(5.8,femf,femD))
    sources=[__file__,str(FEM48),str(DEST/'H_inputs.json'),str(DEST/'V_inputs.json'),str(DEST/'line_fixture_diagnostic.json')]
    metrics['source_sha256']={str(__import__('pathlib').Path(p).relative_to(ROOT)):hashlib.sha256(__import__('pathlib').Path(p).read_bytes()).hexdigest() for p in sources}
    (DEST/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
    # Figures and numbers only: the notes are written by hand.
    print(json.dumps(metrics,indent=2))


if __name__=='__main__':main()
