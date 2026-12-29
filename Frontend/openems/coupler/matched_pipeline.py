"""Run both independent boxed or Mur-control excitations; save full 50-ohm S."""
import argparse,json,subprocess,sys
import numpy as np
from .model import HERE
from .validation_pipeline import rotation_is_exact,reconstruct,ROT

CASE='coupler_boxed_PEC_20um'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--environment',choices=['boxed','mur'],default='boxed')
    parser.add_argument('--collect-only',action='store_true',help='Reconstruct completed independent runs without starting a solver')
    args=parser.parse_args()
    case=CASE if args.environment=='boxed' else 'coupler_mur_PEC_20um'
    assert rotation_is_exact()
    for port in ([] if args.collect_only else [1,2]):
        folder=HERE/'results'/case/f'p{port}_step0.02'
        if (folder/'model.json').exists():
            assert json.loads((folder/'model.json').read_text())['status']=='completed'
            continue
        subprocess.run([sys.executable,'-u','-m','coupler.model','--run','--threads','8',
            '--case',case,'--mesh-profile','optimized','--pulse-bandwidth-ghz','3',
            '--environment',args.environment,'--excite-port',str(port)],cwd=HERE.parent,check=True)
    for port in [1,2]:
        state=json.loads((HERE/'results'/case/f'p{port}_step0.02/model.json').read_text())
        if state['status']!='completed':raise RuntimeError(f'P{port} is not complete: '+state['status'])
    waves=[np.load(HERE/'results'/case/f'p{p}_step0.02/waves.npz') for p in [1,2]]
    S,cond=reconstruct(np.array([w['incident'] for w in waves]),np.array([w['reflected'] for w in waves]),ROT)
    folder=HERE/'results'/case
    np.savez_compressed(folder/'network50.npz',f=waves[0]['f'],Smat50=S,condition=cond)
    audit=dict(max_condition=float(cond.max()),max_reciprocity_error=float(abs(S-S.transpose(0,2,1)).max()),
               max_network_sigma=float(np.linalg.svd(S,compute_uv=False)[:,0].max()),exact_rotation_verified=True,environment=args.environment)
    (folder/'validation.json').write_text(json.dumps(audit,indent=2)+'\n');print(audit,flush=True)


if __name__=='__main__':main()
