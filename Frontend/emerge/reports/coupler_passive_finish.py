"""Complete capped optimizer points and add a same-grid unsmoothed control."""
import json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import least_squares
from . import coupler_passive as p
from . import coupler_deembed as m


def finish(j):
    path=p.OUT/f'case_{j}.npz';d=dict(np.load(path));f=d['f']
    metadata=json.loads((p.OUT/'inputs.json').read_text());indices=np.array(metadata['frequency_indices'])
    assert len(f)==len(indices)
    _,data,_=m.line_data();data={k:tuple(v[indices] for v in rows) for k,rows in data.items()}
    measured,_=m.coupler_data(m.HSRC,m.H_FILES);measured=measured[indices]
    loads={k:m.load(m.HSRC/f'S11_load_{k}.s1p')[1][indices,0] for k in 'abc'}
    bad=np.flatnonzero(~d['launch_success']);lo=np.full(10,-np.inf);lo[6:8]=0
    for i in bad:
        obs=np.concatenate([[data[k][0][i],data[k][1][i],data[k][2][i]] for k in p.KEYS[j]])
        def residual(q):
            E,gamma,gr=p.launch(q)
            return m.stack(np.concatenate([m.line_model(E[0,0],E[1,1],E[0,1]**2,gamma,gr,m.LINES[k]) for k in p.KEYS[j]])-obs)
        seed=p.launch_seed(*d['launch_terms'][i])
        sol=least_squares(residual,seed,bounds=(lo,np.full(10,np.inf)),max_nfev=5000,
                          ftol=1e-10,xtol=1e-10,gtol=1e-9)
        E,gamma,gr=p.launch(sol.x)
        d['launch_terms'][i]=[E[0,0],E[1,1],E[0,1]**2,gamma,gr]
        d['launch_rms'][i]=np.sqrt(np.mean(sol.fun**2));d['launch_sigma'][i]=np.linalg.svd(E,compute_uv=False)[0]
        d['launch_nfev'][i]=sol.nfev;d['launch_success'][i]=sol.success;d['launch_optimality'][i]=sol.optimality
    terms=d['launch_terms']
    groups=[('core',m.FEED,0)]
    if j==0:groups += [('shorter_2p3mm',m.FEED-.0023,0),('longer_2p3mm',m.FEED+.0023,0),('reflection_only_minus60',m.FEED,-np.pi/3)]
    for name,length,angle in groups:
        redo=np.unique(np.r_[bad,np.flatnonzero(~d[name+'_success'])])
        if not len(redo):continue
        x2=np.exp(-2*terms[redo,3]*length)
        fix=(terms[redo,0],terms[redo,1]*x2*np.exp(1j*angle),terms[redo,2]*x2)
        old=np.array([m.core_matrix(*row[:4]) for row in d[name+'_rows'][redo]])
        result=p.fit_core(f[redo],measured[redo],{k:v[redo] for k,v in loads.items()},fix,old,budget=3000)
        for key,value in result.items():d[name+'_'+key][redo]=value
    if j==0:
        q=np.exp(-1j*np.pi/3)
        d['physical_phase_extension_rows']=d['core_rows'].copy()
        d['physical_phase_extension_rows'][:,:4]/=q
        x2=np.exp(-2*terms[:,3]*m.FEED)
        reflected=np.array([[[a,np.sqrt(t)],[np.sqrt(t),b]] for a,b,t in
                            zip(terms[:,0],terms[:,1]*x2*q,terms[:,2]*x2)])
        d['reflection_only_minus60_fixture_sigma']=np.linalg.svd(reflected,compute_uv=False)[:,0]
    seed=np.load(m.CACHE/'7c9b5ae3c2d72e36.npy',allow_pickle=True).item()
    raw=seed['launches'][p.KEYS[j]]['raw'][indices]
    x2=np.exp(-2*raw[:,3]*m.FEED)
    control=m.solve_core(f,measured,m.H_FILES,loads,(raw[:,0],raw[:,1]*x2,raw[:,2]*x2))
    d['control_rows']=np.column_stack([control[k] for k in ['S11','S21','S31','S41','gr']])
    d['control_rms']=control['rms']
    d['control_launch_terms']=raw
    d['control_launch_rms']=seed['launches'][p.KEYS[j]]['rms'][indices]
    np.savez_compressed(path,**d)
    print(j,'complete; failed launch/core:',np.sum(~d['launch_success']),np.sum(~d['core_success']),flush=True)


def main():
    with ProcessPoolExecutor(max_workers=4) as pool:list(pool.map(finish,range(4)))


if __name__=='__main__':main()
