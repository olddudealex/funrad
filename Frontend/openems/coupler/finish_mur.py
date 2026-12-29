"""Collect completed Mur drives and rebuild local reports; no new EM solve."""
import json,subprocess,sys
import numpy as np
from .model import HERE
from .validation_pipeline import wait_complete

ROOT=HERE.parents[2]
CASE=HERE/'results/coupler_mur_PEC_20um'


def command(python,module,cwd,*args):
    print('REBUILD',module,flush=True)
    subprocess.run([str(python),'-m',module,*args],cwd=cwd,check=True)


def main():
    states=[wait_complete(CASE/f'p{p}_step0.02') for p in [1,2]]
    baseline=json.loads((HERE/'results/coupler_closed_probe_20um/p1_step0.02/model.json').read_text())
    for key in ['grid','er','dielectric_conductivity_S_per_m','ports','outline_sha256',
                'requested_core_step_mm','mesh_profile','current_probe_z_mm','excitation_bandwidth_parameter_GHz']:
        assert states[0][key]==states[1][key]==baseline[key],key
    command(sys.executable,'coupler.matched_pipeline',HERE.parent,'--environment','mur','--collect-only')
    d=np.load(CASE/'network50.npz');s=d['Smat50'];band=(d['f']>=5.725e9)&(d['f']<=5.875e9)
    assert np.isfinite(s).all()
    assert np.linalg.svd(s[band],compute_uv=False)[:,0].max()<1.01,'Target-band passivity check failed'
    command(sys.executable,'coupler.unshielded_report',HERE.parent)
    emerge=ROOT/'Frontend/emerge'
    python=emerge/'.venv-emerge3/Scripts/python.exe'
    for module in ['reports.coupler_measurements','reports.coupler_deembed_ranges','reports.coupler_new_session_report']:
        command(python,module,emerge)
    command(sys.executable,'unittest',HERE.parent,'discover','-s','tests','-q')
    print('MUR CONTROL AND LOCAL REPORTS COMPLETE',flush=True)


if __name__=='__main__':main()
