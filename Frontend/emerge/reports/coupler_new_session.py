"""Reconstruct new H/V connector-plane networks with named A/B terminations.

No mirror symmetry, old coupler files, FEM fitting, or old load letters.
Only reciprocity is imposed; instrument receiver reflection is a nuisance fit.
"""
import re,json,hashlib,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import least_squares
from .coupler_deembed import MEAS,OUT,ROOT,db,load

SOURCE=MEAS/'2026-12-13-remeasurements';DEST=OUT/'couplers_2026_12_13'
TRI=np.triu_indices(4)


def read(board):
    paths=sorted(SOURCE.glob(f'{board}_??_IN*.s2p'));assert len(paths)==16,(board,len(paths))
    configs=[];observations=[];f=None
    for path in paths:
        match=re.fullmatch(r'[HV]_(\d\d)_IN([1-4])_RX([1-4])_A([1-4])_B([1-4])\.s2p',path.name)
        assert match,path
        number,src,rx,a,b=map(int,match.groups());assert number==len(configs)+1
        assert len({src,rx,a,b})==4
        ff,s=load(path)
        if f is None:f=ff
        assert np.array_equal(f,ff) and s.shape==(1001,4) and np.max(abs(s[:,2:]))==0,path
        configs.append([src-1,rx-1,a-1,b-1]);observations.append(s[:,:2])
    return f,np.array(configs),np.array(observations).transpose(1,0,2),paths


def matrix(p):
    s=np.zeros((4,4),complex);s[TRI]=p[:10]+1j*p[10:20]
    s=s+s.T-np.diag(np.diag(s));return s


def disc(w):return w/np.sqrt(1+abs(w)**2)


def observe(s,gr,configs,gA,gB):
    n=len(configs);g=np.zeros((n,4),complex);rows=np.arange(n)
    g[rows,configs[:,1]]=gr;g[rows,configs[:,2]]=gA;g[rows,configs[:,3]]=gB
    incident=np.eye(4,dtype=complex)[configs[:,0]]
    a=np.linalg.solve(np.eye(4)[None]-g[:,:,None]*s[None],incident[:,:,None])[:,:,0]
    b=a@s.T
    return np.column_stack([b[rows,configs[:,0]],b[rows,configs[:,1]]])


def seed(configs,y,gr):
    s=np.zeros((4,4),complex);counts=np.zeros((4,4))
    for (src,rx,_,_),values in zip(configs[:12],y[:12]):
        s[src,src]+=values[0];counts[src,src]+=1
        s[rx,src]+=values[1];counts[rx,src]+=1
        s[src,rx]+=values[1];counts[src,rx]+=1
    s/=np.maximum(counts,1);z=s[TRI]
    return np.r_[z.real,z.imag,gr.real,gr.imag]


def fit(f,configs,y,A,B,train=16,receiver=True):
    networks=[];gamma=[];rms=[];heldout=[];success=[];rank=[];condition=[];previous=None
    for i,fv in enumerate(f):
        def residual(p):
            gr=disc(p[20]+1j*p[21]) if receiver else 0
            r=(observe(matrix(p),gr,configs[:train],A[i],B[i])-y[i,:train]).ravel()
            return np.r_[r.real,r.imag]
        starts=[seed(configs,y[i],0j)] if previous is None else [previous]
        if previous is None and receiver:starts += [seed(configs,y[i],z) for z in [.2j,-.2j,.2+0j]]
        results=[least_squares(residual,start,max_nfev=300,ftol=1e-10,xtol=1e-10,gtol=1e-9) for start in starts]
        best=min(results,key=lambda r:np.sum(r.fun**2));previous=best.x
        s=matrix(best.x);gr=disc(best.x[20]+1j*best.x[21]) if receiver else 0
        full=observe(s,gr,configs,A[i],B[i])-y[i]
        networks.append(s);gamma.append(gr);rms.append(np.sqrt(np.mean(best.fun**2)))
        heldout.append(np.sqrt(np.mean(np.r_[full[12:].real.ravel(),full[12:].imag.ravel()]**2)))
        sv=np.linalg.svd(best.jac[:,:22 if receiver else 20],compute_uv=False)
        rank.append(np.sum(sv>sv[0]*1e-8));condition.append(sv[0]/max(sv[-1],1e-16));success.append(best.success)
    return dict(S=np.array(networks),gr=np.array(gamma),rms=np.array(rms),heldout=np.array(heldout),
                success=np.array(success),rank=np.array(rank),condition=np.array(condition))


def worker(board):
    start=time.time();f,configs,y,paths=read(board)
    indices=np.arange(len(f))
    A=load(SOURCE/'S11-load-A.s1p')[1][indices,0];B=load(SOURCE/'S11-load-B.s1p')[1][indices,0]
    freq=f[indices];ys=y[indices];arrays=dict(f=freq,indices=indices,configs=configs,observations=ys)
    for name,args in [('all',{}),('holdout',dict(train=12)),('Aideal',{}),('receiver_matched',dict(receiver=False))]:
        fitted=fit(freq,configs,ys,np.zeros_like(A) if name=='Aideal' else A,B,**args)
        arrays.update({name+'_'+k:v for k,v in fitted.items()})
        print(board,name,'completed',time.time()-start,flush=True)
    DEST.mkdir(exist_ok=True,parents=True);np.savez_compressed(DEST/f'{board}_network.npz',**arrays)
    files=paths+[SOURCE/'S11-load-A.s1p',SOURCE/'S11-load-B.s1p',Path(__file__)]
    (DEST/f'{board}_inputs.json').write_text(json.dumps({str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                                                     for p in files},indent=2)+'\n')


def main():
    with ProcessPoolExecutor(max_workers=2) as pool:list(pool.map(worker,['H','V']))


if __name__=='__main__':main()
