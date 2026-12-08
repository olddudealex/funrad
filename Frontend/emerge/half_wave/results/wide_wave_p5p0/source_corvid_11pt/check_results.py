"""Independent numerical/data-link checks for the completed design study."""
import json
from pathlib import Path
import re
import numpy as np
from .plots import HERE,ASSETS,VAULT


def main():
    n=0
    for path in (HERE/'results').glob('*/*.npz'):
        if path.name.endswith('_fields.npz'):continue
        data=np.load(path);meta=json.loads(path.with_suffix('.json').read_text())
        s=data['Smat50'];f=data['f']
        assert meta['status']=='completed',path
        assert s.shape==(len(f),4,4) and np.isfinite(s).all(),path
        assert np.allclose(f,np.array(meta['frequency_GHz'])*1e9,rtol=0,atol=.01),path
        assert np.max(abs(s-s.transpose(0,2,1)))<5e-4,path
        assert np.max(np.linalg.svd(s,compute_uv=False))<1.005,path
        assert np.all((data['Z0'].real>35)&(data['Z0'].real<65)),path
        n+=1
    for case,name in [('length_13p9_fine','half_wave_er4p4_refined.s4p'),('er4p8','half_wave_er4p8.s4p')]:
        values=[]
        for line in (ASSETS/name).read_text().splitlines():
            if line and line[0] not in '!#':values.extend(map(float,line.split()))
        a=np.array(values).reshape(-1,33)
        pairs=a[:,1:].reshape(-1,16,2)
        s=(pairs[...,0]+1j*pairs[...,1]).reshape(-1,4,4).transpose(0,2,1)
        original=np.load(HERE/'results'/case/'corvid_11pt.npz')
        assert np.max(abs(s-original['Smat50']))<1e-12
        assert np.allclose(a[:,0]*1e9,original['f'],atol=.01)
    report=VAULT/'Frontend'/'Coupler'/'Half-wave Coupler Design.md'
    text=report.read_text(encoding='utf-8')
    from urllib.parse import unquote
    for link in re.findall(r'\]\(([^)]+)\)',text):
        if '://' in link:continue
        assert (report.parent/unquote(link)).exists(),link
    assert text.count('$$')%2==0
    assert not re.search(r'\bnan\b',text,re.I)
    print(f'PASS: {n} FEM outputs, passivity/reciprocity/port/frequency checks, Touchstone round trips and all report links.')
    audit=np.load(HERE/'results'/'lossless_fine_unclipped'/'corvid_1pt.npz')['Smat50'][0]
    print(f'OPEN PHYSICS CHECK: lossless refined P1 output power = {np.sum(abs(audit[:,0])**2):.5f}, expected 1. This is documented, not a passed energy-conservation check.')


if __name__=='__main__':main()
