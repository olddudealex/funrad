"""Constrained de-embedding, without FEM or clipping fitted S-parameters.

Reciprocal launch: Z=L L^T+jX, X=X^T real, S=(Z-I)(Z+I)^-1.
Mirror-symmetric core: fixed real Hadamard modes, each modal eigenvalue
exp(j*phase)/(1+s²). These parameterisations guarantee pointwise passivity.
Receiver Gamma is inside the unit disc; line attenuation is nonnegative.
Independent frequency samples do NOT enforce broadband causality.
"""
from pathlib import Path
import argparse
import hashlib
import json
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import least_squares
from . import coupler_deembed as m

OUT=m.OUT/'passive'
Q=.5*np.array([[1,1,1,1],[1,1,-1,-1],[1,-1,1,-1],[1,-1,-1,1]])
KEYS=[v[1] for v in m.VARIANTS[:4]]


def disc(w):return w/np.sqrt(1+abs(w)**2)
def undisc(g):return g/np.sqrt(max(1-abs(g)**2,1e-5))


def launch(p):
    L=np.array([[p[0],0],[p[1],p[2]]])
    Z=L@L.T+1j*np.array([[p[3],p[4]],[p[4],p[5]]])
    E=np.linalg.solve(Z+np.eye(2),Z-np.eye(2))
    return E,10*p[6]+200j*p[7],disc(p[8]+1j*p[9])


def launch_seed(e00,e11,t,gamma,gr):
    E=np.array([[e00,np.sqrt(t)],[np.sqrt(t),e11]])
    # Feasible INITIAL guess only; outputs are fitted via passive parameters.
    E=E*min(1,.98/np.linalg.svd(E,compute_uv=False)[0])
    Z=np.linalg.solve(np.eye(2)-E,np.eye(2)+E)
    vals,vec=np.linalg.eigh(Z.real)
    R=(vec*np.maximum(vals,1e-6))@vec.T
    L=np.linalg.cholesky(R);g=undisc(gr*min(1,.95/max(abs(gr),1e-12)))
    return np.array([L[0,0],L[1,0],L[1,1],Z[0,0].imag,Z[0,1].imag,Z[1,1].imag,
                     max(gamma.real,1e-4)/10,max(gamma.imag,1)/200,g.real,g.imag])


def core(p):
    eigen=np.exp(1j*p[4:8])/(1+p[:4]**2)
    return (Q*eigen)@Q.T,disc(p[8]+1j*p[9])


def core_seed(S,gr):
    eigen=np.diag(Q.T@S@Q)
    eigen=eigen*np.minimum(1,.98/np.maximum(abs(eigen),1e-12))
    g=undisc(gr*min(1,.95/max(abs(gr),1e-12)))
    return np.r_[np.sqrt(1/np.maximum(abs(eigen),1e-8)-1),np.angle(eigen),g.real,g.imag]


def fit_core(freq,measured,loads,fix,old,budget=250):
    rows=[];rms=[];sigmas=[];bestprev=None;nfev=[];success=[];optimality=[]
    for i,f in enumerate(freq):
        def residual(p):
            S,gr=core(p)
            return m.stack(m.observe(m.embed(S,*[v[i] for v in fix]),m.H_FILES,loads,i,gr)-measured[i])
        starts=[core_seed(old[i],.1j)]
        if bestprev is not None:starts.append(bestprev)
        sols=[least_squares(residual,start,max_nfev=budget,ftol=1e-10,xtol=1e-10,gtol=1e-9) for start in starts]
        best=min(sols,key=lambda a:np.sum(a.fun**2));bestprev=best.x
        S,gr=core(best.x);rows.append(np.r_[S[0],gr]);rms.append(np.sqrt(np.mean(best.fun**2)))
        sigmas.append(np.linalg.svd(S,compute_uv=False)[0]);nfev.append(best.nfev)
        success.append(best.success);optimality.append(best.optimality)
    return dict(rows=np.array(rows),rms=np.array(rms),sigma=np.array(sigmas),nfev=np.array(nfev),
                success=np.array(success),optimality=np.array(optimality))


def worker(job):
    index,indices=job;start=time.time();keys=KEYS[index]
    f,data,sources=m.line_data();f=f[indices]
    data={k:tuple(v[indices] for v in values) for k,values in data.items()}
    cache=np.load(m.CACHE/'7c9b5ae3c2d72e36.npy',allow_pickle=True).item()
    oldlaunch=cache['launches'][keys]
    oldcore=cache['solved'][m.VARIANTS[index][0]]
    oldS=np.array([m.core_matrix(*v) for v in zip(*[oldcore[k][indices] for k in ['S11','S21','S31','S41']])])
    terms=[];lrms=[];lsigma=[];nfev=[];success=[];optimality=[];previous=None
    lo=np.full(10,-np.inf);lo[6:8]=0
    for i,fv in enumerate(f):
        values=np.concatenate([[data[k][0][i],data[k][1][i],data[k][2][i]] for k in keys])
        def residual(p):
            E,gamma,gr=launch(p)
            pred=np.concatenate([m.line_model(E[0,0],E[1,1],E[0,1]**2,gamma,gr,m.LINES[k]) for k in keys])
            return m.stack(pred-values)
        j=indices[i]
        seed=launch_seed(*[oldlaunch[k][j] for k in ['e00','e11','t','gamma','gr']])
        starts=[seed]+([previous] if previous is not None else [])
        sols=[least_squares(residual,s,bounds=(lo,np.full(10,np.inf)),max_nfev=300,
                            ftol=1e-10,xtol=1e-10,gtol=1e-9) for s in starts]
        sol=min(sols,key=lambda a:np.sum(a.fun**2));previous=sol.x
        E,gamma,gr=launch(sol.x)
        terms.append([E[0,0],E[1,1],E[0,1]**2,gamma,gr])
        lrms.append(np.sqrt(np.mean(sol.fun**2)));lsigma.append(np.linalg.svd(E,compute_uv=False)[0]);nfev.append(sol.nfev)
        success.append(sol.success);optimality.append(sol.optimality)
        if i%20==0:print(f'case {index}: launch {i+1}/{len(f)}',flush=True)
    terms=np.array(terms)
    loads={k:m.load(m.HSRC/f'S11_load_{k}.s1p')[1][indices,0] for k in 'abc'}
    measured,_=m.coupler_data(m.HSRC,m.H_FILES);measured=measured[indices]
    def fixtures(length,rotation=0):
        x2=np.exp(-2*terms[:,3]*length)
        return terms[:,0],terms[:,1]*x2*np.exp(1j*rotation),terms[:,2]*x2
    fix=fixtures(m.FEED)
    fitted=fit_core(f,measured,loads,fix,oldS)
    extras={}
    if index==0:
        def transformed_seed(newfix):
            guesses=[]
            for i in range(len(f)):
                network=m.embed(m.core_matrix(*fitted['rows'][i,:4]),*[v[i] for v in fix])
                X=(network-newfix[0][i]*np.eye(4))/newfix[2][i]
                guesses.append(np.linalg.solve(np.eye(4)+X*newfix[1][i],X))
            return np.array(guesses)
        for label,dl in [('shorter_2p3mm',-.0023),('longer_2p3mm',.0023)]:
            print('case 0:',label,flush=True)
            newfix=fixtures(m.FEED+dl)
            extras[label]=fit_core(f,measured,loads,newfix,transformed_seed(newfix))
        changed=fixtures(m.FEED,-np.pi/3)
        Echanged=np.array([[[a,np.sqrt(t)],[np.sqrt(t),b]] for a,b,t in zip(*changed)])
        sigma=np.linalg.svd(Echanged,compute_uv=False)[:,0]
        print('case 0: reflection-only minus60 diagnostic',flush=True)
        extras['reflection_only_minus60']=fit_core(f,measured,loads,changed,transformed_seed(changed))
        extras['reflection_only_minus60']['fixture_sigma']=sigma
        # A physical lossless -30° one-way extension is a unitary congruence.
        phase=np.exp(-1j*np.pi/3)
        physical=(fix[0],fix[1]*phase,fix[2]*phase)
        shifted=fitted['rows'][:,:4]/phase
        error=[]
        for i in range(len(f)):
            oldnet=m.embed(m.core_matrix(*fitted['rows'][i,:4]),*[v[i] for v in fix])
            newnet=m.embed(m.core_matrix(*shifted[i]),*[v[i] for v in physical])
            error.append(np.max(abs(oldnet-newnet)))
        extras['physical_phase_extension']=dict(rows=np.column_stack([shifted,fitted['rows'][:,4]]),
                                                network_roundtrip_error=np.array(error))
    arrays=dict(f=f,launch_terms=terms,launch_rms=np.array(lrms),launch_sigma=np.array(lsigma),
                launch_nfev=np.array(nfev),launch_success=np.array(success),launch_optimality=np.array(optimality),
                **{f'core_{k}':v for k,v in fitted.items()})
    for name,row in extras.items():arrays.update({f'{name}_{k}':v for k,v in row.items()})
    OUT.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(OUT/f'case_{index}.npz',**arrays)
    print(f'case {index} completed in {time.time()-start:.1f}s',flush=True)
    return index


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--pilot',action='store_true');args=parser.parse_args()
    if args.pilot:indices=np.array([425,500,575])
    else:indices=np.unique(np.r_[np.arange(0,1001,10),np.arange(425,576,5)])
    OUT.mkdir(exist_ok=True,parents=True)
    _,_,files=m.line_data();files += [m.HSRC/x[0] for x in m.H_FILES]+[m.HSRC/f'S11_load_{k}.s1p' for k in 'abc']
    metadata=dict(frequency_indices=indices.tolist(),pilot=args.pilot,
                  method='Passive reciprocal impedance parameterization; mirror core; no post-fit S clipping or smoothing',
                  causality_enforced=False,source_sha256={str(p.relative_to(m.ROOT)):m.sha(p)
                  for p in files+[Path(__file__),m.CACHE/'7c9b5ae3c2d72e36.npy']})
    (OUT/'inputs.json').write_text(json.dumps(metadata,indent=2)+'\n')
    with ProcessPoolExecutor(max_workers=4) as pool:list(pool.map(worker,[(i,indices) for i in range(4)]))


if __name__=='__main__':main()
