"""Fresh-session common-launch diagnostic. No November data or symmetry of core.

Line lengths include the 4.8 mm between trace endpoints and pad centres.
Only the fixture assumes identical launches. Direct/reverse observations remain
separate residuals, exposing departures from that assumption.
"""
import json,hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from .coupler_new_session import SOURCE,DEST,load,disc,db
from .coupler_deembed import FEED,C0,ROOT

SUBSETS={'all':[10,40,90],'10_90':[10,90],'10_40':[10,40],'40_90':[40,90]}


def terms(p):
    return (p[0]+1j*p[1],p[2]+1j*p[3],p[4]+1j*p[5],
            10*p[6]+200j*p[7],disc(p[8]+1j*p[9]))


def predict(p,lengths,ga):
    e00,e11,t,gamma,gr=terms(p)
    x=np.exp(-gamma*lengths);loop=1-e11**2*x*x
    r=e00+t*x*x*e11/loop;v=t*x/loop
    return np.column_stack([r+v*v*gr/(1-r*gr),v/(1-r*gr),r+v*v*ga/(1-r*ga)])


def remove_fixture(network,p):
    """Remove four copies of the shared launch plus measured-route feed."""
    e00,e11,t,gamma,_=terms(p)
    tau=t*np.exp(-2*gamma*FEED);f22=e11*np.exp(-2*gamma*FEED)
    x=(network-e00*np.eye(4))/tau
    return np.linalg.solve(np.eye(4)+x*f22,x)


def main():
    a=load(SOURCE/'S11-load-A.s1p')[1][:,0];n=np.load(DEST/'H_network.npz');f=n['f']
    indices=np.unique(np.r_[np.arange(0,1001,10),np.arange(425,576,5)])
    data={}
    for length in [10,40,90]:
        directions=[]
        for d in ['direct','reverse']:
            ff,s=load(SOURCE/f'H_Line{length}mm_{d}.s2p')
            ff,r=load(SOURCE/f'H_Line{length}mm_{d}_termA.s1p')
            directions.append(np.column_stack([s[:,0],s[:,1],r[:,0]]))
        data[length]=np.array(directions).transpose(1,0,2)
    arrays={'f':f[indices],'indices':indices};summary={}
    connector_network={board:np.load(DEST/f'{board}_network.npz')['all_S'] for board in ['H','V']}
    for name,lengths in SUBSETS.items():
        ll=np.repeat((np.array(lengths)+4.8)/1000,2)
        y=np.concatenate([data[l] for l in lengths],axis=1)
        rows=[];rms=[];previous=None
        for i in indices:
            beta=2*np.pi*f[i]*1e9*np.sqrt(3.48)/C0;gam=4.5+1j*beta
            t0=np.mean(data[10][i,:,1])/np.exp(-gam*.0148)
            p0=np.array([0,0,0,0,t0.real,t0.imag,.45,beta/200,0,0])
            def residual(p):
                z=(predict(p,ll,a[i])-y[i]).ravel()
                return np.r_[z.real,z.imag]
            lower=np.full(10,-np.inf);lower[[6,7]]=0
            best=least_squares(residual,p0 if previous is None else previous,bounds=(lower,np.full(10,np.inf)),max_nfev=300)
            previous=best.x;rows.append(best.x);rms.append(np.sqrt(np.mean(best.fun**2)))
        params=np.array(rows);arrays[name+'_params']=params;arrays[name+'_rms']=np.array(rms)
        core={board:[] for board in connector_network};launchsigmas=[];launchgain=[];column_gain=[]
        for j,i in enumerate(indices):
            e00,e11,t,gamma,gr=terms(params[j])
            launch=np.array([[e00,np.sqrt(t)],[np.sqrt(t),e11]])
            launchsigmas.append(np.linalg.svd(launch,compute_uv=False)[0])
            launchgain.append(float(db(np.sqrt(t))))
            column_gain.append(float(10*np.log10(np.max(np.sum(abs(launch)**2,axis=0)))))
            for board,networks in connector_network.items():core[board].append(remove_fixture(networks[i],params[j]))
        for board,samples in core.items():arrays[name+f'_{board}_core']=np.array(samples)
        arrays[name+'_launch_sigma']=np.array(launchsigmas)
        arrays[name+'_launch_S21_dB']=np.array(launchgain)
        arrays[name+'_launch_single_drive_total_dB']=np.array(column_gain)
        j=np.argmin(abs(f[indices]-5.8));e00,e11,t,gamma,gr=terms(params[j]);s=core['H'][j]
        d=np.array([db(s[[2,3,0,1][p],p])-db(s[[3,2,1,0][p],p]) for p in range(4)])
        summary[name]=dict(rms_5p8=rms[j],launch_sigma_5p8=launchsigmas[j],core_sigma_5p8=float(np.linalg.svd(s,compute_uv=False)[0]),
            conditional_core_D_5p8=d.tolist(),eps_5p8=float((gamma.imag*C0/(2*np.pi*5.8e9))**2),
            attenuation_dB_per_cm_5p8=float(gamma.real*8.685889638/100),e00=[e00.real,e00.imag],e11=[e11.real,e11.imag],t=[t.real,t.imag],receiver=[gr.real,gr.imag])
        summary[name].update(launch_S21_5p8_dB=launchgain[j],launch_worst_case_gain_5p8_dB=float(db(launchsigmas[j])),
            launch_single_drive_total_5p8_dB=column_gain[j],
            conditional_core_per_board={board:dict(D_5p8=[float(db(samples[j][[2,3,0,1][p],p])-db(samples[j][[3,2,1,0][p],p])) for p in range(4)],
                core_sigma_5p8=float(np.linalg.svd(samples[j],compute_uv=False)[0])) for board,samples in core.items()})
    sources=list(SOURCE.glob('H_Line*'))+[SOURCE/'S11-load-A.s1p',DEST/'H_network.npz',DEST/'V_network.npz',Path(__file__)]
    summary['source_sha256']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    np.savez_compressed(DEST/'line_fixture_diagnostic.npz',**arrays)
    (DEST/'line_fixture_diagnostic.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
