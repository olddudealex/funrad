"""Read the saved configuration and run its waveform engine; never edit it."""
from pathlib import Path
import sys, copy, json, hashlib
from datetime import date
import numpy as np

root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'Simulation'))
import blocks
from config import load_configuration, configuration_hash, ENGINE_VERSION
from graph.node_graph import NodeGraph

source=root/'Simulation/configs/FunRad.RevA.toyradar'
document,_=load_configuration(source)
params={b['id']:b['params'] for b in document['blocks']}
results={}
for mode in ['leakage','target','combined']:
    doc=copy.deepcopy(document)
    if mode=='leakage':
        # Diagnostic reroute: same leakage path, with the target contribution excluded.
        for c in doc['connections']:
            if c['dst_block']=='rx_lna':c.update(src_block='tx_rx_leakage',src_port='rf_out')
    if mode=='target':
        next(b for b in doc['blocks'] if b['id']=='rx_sum')['params']['add_enabled']=False
    graph=NodeGraph();graph.from_dict(doc);graph.run(strict=True)
    pre=graph.get_last_signal('if_filter_2');i=pre['I_out'];q=pre['Q_out']
    # Settled portion of first ramp, excluding filter startup and ramp reset.
    a=int(.1e-3*i.sample_rate_hz);b=int(.8e-3*i.sample_rate_hz)
    z=i.samples[a:b].real+1j*q.samples[a:b].real
    adc=graph.get_last_signal('adc')['I_out']
    aa=int(.1e-3*adc.sample_rate_hz);bb=int(.8e-3*adc.sample_rate_hz)
    results[mode]={
        'settled_complex_magnitude_v':float(np.median(np.abs(z))),
        'settled_mean_i_v':float(np.mean(z.real)),
        'settled_mean_q_v':float(np.mean(z.imag)),
        'analytical_channel_dbv':float(i.voltage_dbv),
        'analytical_channel_v':float(10**(i.voltage_dbv/20)),
        'adc_i_min_v':float(np.min(adc.samples[aa:bb].real)),
        'adc_i_max_v':float(np.max(adc.samples[aa:bb].real)),
    }
    if mode=='leakage':
        results[mode]['path_dbm']={bid:float(next(iter(graph.get_last_signal(bid).values())).power_dbm) for bid in ['tx_coupler','tx_rx_leakage','rx_lna','iq_demodulator']}
snapshot={
    'source':'Simulation/configs/FunRad.RevA.toyradar',
    'captured_date':date.today().isoformat(),'engine_version':ENGINE_VERSION,
    'configuration_sha256':configuration_hash(document),
    'waveform_source_sha256':{name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in ['Simulation/blocks/rx_path.py','Simulation/blocks/tx_path.py','Simulation/blocks/passive.py','Simulation/blocks/summing.py']},
    'configured':params,'results':results,
    'leakage_v':results['leakage']['settled_complex_magnitude_v'],
    'target_v':results['target']['settled_complex_magnitude_v'],
    'target_range_m':params['target']['distance_m'],
    'leakage_loss_db':params['tx_rx_leakage']['isolation_db'],
    'adc_peak_v':params['adc']['full_scale_pm_v'],'adc_bits':params['adc']['bits'],
    'sample_rate_hz':params['adc']['sample_rate_mhz']*1e6,
    'chirp_bandwidth_hz':params['pll_vco']['bandwidth_mhz']*1e6,
    'chirp_duration_s':params['pll_vco']['chirp_duration_ms']*1e-3,
}
out=Path(__file__).with_name('simulator-snapshot.json')
out.write_text(json.dumps(snapshot,indent=2,allow_nan=False),encoding='utf-8')
print(json.dumps({k:snapshot[k] for k in ['leakage_v','target_v','leakage_loss_db','adc_peak_v']}))
