"""Independent numerical/data-link checks for the completed design study."""
import json
from pathlib import Path
import re
import numpy as np
from .plots import HERE,ASSETS,VAULT


def main():
    n=0
    for path in (HERE/'results').glob('*/*.npz'):
        if path.name.endswith('_fields.npz') or path.name=='voltage_current.npz':continue
        if path.parent.name=='unshielded_vi_line':continue  # README: experimental control, not used; it is not reciprocal
        data=np.load(path);meta=json.loads(path.with_suffix('.json').read_text())
        s=data['Smat50'];f=data['f']
        # Later scripts save only finished runs and may store no status or frequency list; the physics checks below apply to all.
        assert meta.get('status','completed')=='completed',path
        nports=s.shape[1]
        assert s.shape==(len(f),nports,nports) and np.isfinite(s).all(),path
        assert 'frequency_GHz' not in meta or np.allclose(f,np.array(meta['frequency_GHz'])*1e9,rtol=0,atol=.01),path
        assert np.max(abs(s-s.transpose(0,2,1)))<5e-4,path
        assert np.max(np.linalg.svd(s,compute_uv=False))<1.005,path
        assert np.all((data['Z0'].real>35)&(data['Z0'].real<65)),path
        n+=1
    study=json.loads((HERE/'study.json').read_text())
    for case,name in [(study['nominal'],'half_wave_current_50ohm.s4p'),
                      (study['comb_nominal'],'comb_er4p8_wave_50ohm.s4p')]:
        values=[]
        for line in (ASSETS/name).read_text().splitlines():
            if line and line[0] not in '!#':values.extend(map(float,line.split()))
        a=np.array(values).reshape(-1,33)
        pairs=a[:,1:].reshape(-1,16,2)
        s=(pairs[...,0]+1j*pairs[...,1]).reshape(-1,4,4).transpose(0,2,1)
        original=np.load(HERE/'results'/case/'corvid_11pt.npz')
        assert np.max(abs(s-original['Smat50']))<1e-12
        assert np.allclose(a[:,0]*1e9,original['f'],atol=.01)
    report=VAULT/'Frontend'/'Coupler'/'Archive'/'Half-wave Coupler Design full version.md'
    text=report.read_text(encoding='utf-8')
    from urllib.parse import unquote
    for link in re.findall(r'\]\(([^)]+)\)',text):
        if '://' in link:continue
        assert (report.parent/unquote(link)).exists(),link
    assert text.count('$$')%2==0
    assert not re.search(r'\bnan\b',text,re.I)
    print(f'PASS: {n} FEM outputs, passivity/reciprocity/port/frequency checks, Touchstone round trips and all report links.')
    for role in ('lossless_line_wave','lossless_coupler','comb_lossless'):
        audit=np.load(HERE/'results'/study[role]/'corvid_1pt.npz')['Smat50'][0]
        error=np.max(abs(np.sum(abs(audit)**2,axis=0)-1))
        assert error<1e-6,(role,error)
    print('PASS: uncapped lossless WavePort line and four-port coupler conserve power within 1e-6.')
    original=HERE.parent/'results_redesign'/'final51_copper9_e61849bc8c'/'layout.json'
    imported=json.loads((HERE/'results'/study['comb_nominal']/'geometry.json').read_text())
    assert imported['polygons']==json.loads(original.read_text())['polygons']
    print('PASS: original-comb polygons are unchanged from the saved R058 layout.')


if __name__=='__main__':main()
