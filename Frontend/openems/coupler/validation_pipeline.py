"""Validate straight-line probes, then rerun/reconstruct the full coupler.

The original copper/grid has exact 180-degree rotational symmetry. Two
independent excitations and their rotated responses provide four independent
incident vectors. S=B A^-1 accounts for all returning incident waves.
"""
import argparse,json,subprocess,sys,time
from pathlib import Path
import numpy as np
from .model import HERE,OUTLINE

ROOT=HERE.parents[2]
ROT=np.array([3,2,1,0])
CASE='coupler_closed_probe_20um'


def db(x):return 20*np.log10(np.maximum(abs(x),1e-15))


def canonical(p):
    p=np.asarray(p);out=[]
    for i,point in enumerate(p):
        a=point-p[i-1];b=p[(i+1)%len(p)]-point
        if np.linalg.norm(a)<1e-10 or np.linalg.norm(b)<1e-10:continue
        if abs(a[0]*b[1]-a[1]*b[0])<1e-10 and np.dot(a,b)>0:continue
        out.append(tuple(np.round(point,8)))
    return tuple(sorted(out))


def rotation_is_exact():
    data=json.loads(OUTLINE.read_text());L=data['info']['total_x']
    original=sorted(canonical(p) for p in data['polygons'])
    rotated=sorted(canonical(np.array([L,0])-np.array(p)) for p in data['polygons'])
    return original==rotated


def wait_complete(folder):
    start=time.monotonic()
    while True:
        try:meta=json.loads((folder/'model.json').read_text())
        except (FileNotFoundError,json.JSONDecodeError):meta={}
        if meta.get('status')=='completed':return meta
        if meta.get('status') in ['failed','cancelled']:raise RuntimeError(meta)
        if time.monotonic()-start>7200:raise TimeoutError(folder)
        time.sleep(10)


def reconstruct(a,b,permutation):
    # arrays: excitation, port, frequency; output: frequency, port, port.
    columns_a=[a[0],a[1],a[1,permutation],a[0,permutation]] if len(permutation)==4 else [a[0],a[0,permutation]]
    columns_b=[b[0],b[1],b[1,permutation],b[0,permutation]] if len(permutation)==4 else [b[0],b[0,permutation]]
    A=np.stack(columns_a,axis=-1).transpose(1,0,2)
    B=np.stack(columns_b,axis=-1).transpose(1,0,2)
    S=np.linalg.solve(A.transpose(0,2,1),B.transpose(0,2,1)).transpose(0,2,1)
    return S,np.linalg.cond(A)


def line_check():
    folder=HERE/'results/straight_closed_probe/p1_step0.02';meta=wait_complete(folder)
    w=np.load(folder/'waves.npz');imp=np.load(folder/'impedance_probes.npz');f=w['f']/1e9
    S,cond=reconstruct(w['incident'][None],w['reflected'][None],np.array([1,0]))
    band=(f>=5.725)&(f<=5.875);i=np.argmin(abs(f-5.8));z=imp['Z_closed'];legacy=imp['Z_legacy']
    verdict=dict(Z_closed_5p8_real=z[:,i].real.tolist(),Z_legacy_5p8_real=legacy[:,i].real.tolist(),
        S11_5p8_dB=float(db(S[i,0,0])),S21_5p8_dB=float(db(S[i,1,0])),
        max_incident_matrix_condition=float(cond[band].max()),
        max_network_sigma=float(np.linalg.svd(S[band],compute_uv=False)[:,0].max()))
    # A probe enclosure fix should remove the 80-ohm artifact at both ends,
    # consistently across the target band. Do not tune a scale factor.
    checks=dict(impedance_near_physical_line=bool(np.all((z[:,band].real>40)&(z[:,band].real<56))),
        ends_agree=bool(np.max(abs(z[0,band]-z[1,band]))<1.5),
        improvement_over_legacy=bool(np.median(abs(z[:,band].real-48))<.5*np.median(abs(legacy[:,band].real-48))),
        passive_to_numerical_tolerance=bool(verdict['max_network_sigma']<1.01))
    verdict.update(checks=checks,passed=all(checks.values()))
    (folder/'validation.json').write_text(json.dumps(verdict,indent=2)+'\n')
    np.savez_compressed(folder/'network50.npz',f=w['f'],Smat50=S,condition=cond)
    print('LINE VALIDATION',json.dumps(verdict),flush=True)
    if not verdict['passed']:raise RuntimeError('Straight-line validation did not pass; coupler runs not started')
    return verdict


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--line-only',action='store_true');args=parser.parse_args()
    line_check()
    if args.line_only:return
    if not rotation_is_exact():raise RuntimeError('Copper is not exactly rotationally symmetric')
    for port in [1,2]:
        folder=HERE/'results'/CASE/f'p{port}_step0.02'
        if (folder/'model.json').exists():
            if json.loads((folder/'model.json').read_text()).get('status')=='completed':continue
            raise RuntimeError(f'Incomplete previous result: {folder}')
        command=[sys.executable,'-u','-m','coupler.model','--run','--threads','8','--case',CASE,
                 '--mesh-profile','optimized','--pulse-bandwidth-ghz','3','--excite-port',str(port)]
        print('START COUPLER P'+str(port),flush=True)
        subprocess.run(command,cwd=HERE.parent,check=True)
    a=[];b=[]
    for port in [1,2]:
        w=np.load(HERE/'results'/CASE/f'p{port}_step0.02/waves.npz');a.append(w['incident']);b.append(w['reflected'])
    S,condition=reconstruct(np.array(a),np.array(b),ROT)
    dest=HERE/'results'/CASE
    np.savez_compressed(dest/'network50.npz',f=w['f'],Smat50=S,condition=condition)
    audit=dict(exact_rotation_verified=True,excited_ports=[1,2],rotated_ports=[4,3],
        max_incident_matrix_condition=float(condition.max()),
        max_reciprocity_error=float(abs(S-S.transpose(0,2,1)).max()),
        max_network_sigma=float(np.linalg.svd(S,compute_uv=False)[:,0].max()),
        reference_ohms=50)
    (dest/'validation.json').write_text(json.dumps(audit,indent=2)+'\n');print('COUPLER VALIDATION',audit,flush=True)
    subprocess.run([sys.executable,'-m','coupler.validation_report'],cwd=HERE.parent,check=True)


if __name__=='__main__':main()
