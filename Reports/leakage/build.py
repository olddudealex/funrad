"""Rebuild the offline HTML using the locally installed Plotly bundle."""
from pathlib import Path
import subprocess
import shutil
import json
from html import escape

assets = Path(__file__).resolve().parent
template = (assets / 'report-source.html').read_text(encoding='utf-8')
code = (assets / 'report.js').read_text(encoding='utf-8')
sim = json.loads((assets / 'simulator-snapshot.json').read_text(encoding='utf-8'))
rows = [
 ('Configured input','Chirp',f"{sim['chirp_bandwidth_hz']/1e6:g} MHz in {sim['chirp_duration_s']*1e3:g} ms",'Saved PLL block; 5.8 GHz center'),
 ('Configured input','ADC',f"{sim['sample_rate_hz']/1e6:g} MS/s; {sim['adc_bits']} bits; ±{sim['adc_peak_v']} V",'Differential input per I/Q channel; 0.5 mV code step'),
 ('Configured input','TX–RX isolation',f"{sim['leakage_loss_db']:g} dB",'tx_rx_leakage block; TX antenna connector to RX antenna connector, both antenna gains included. Estimate, not measured'),
 ('Configured input','TX trim / PA / RX LNA / mixer / FDA',f"{sim['configured']['tx_attenuator']['attenuation_db']:g} / +19 / +17.9 / +5.8 / +20 dB",'Saved block parameters; complete path is in snapshot JSON'),
 ('Configured input','Target','45 m, 0 dBsm','Saved base configuration; no scenario override'),
 ('Calculated waveform','Settled leakage at ADC input',f"{sim['leakage_v']:.6f} V complex magnitude",'Leakage-only diagnostic run, median |I+jQ| over 0.1–0.8 ms; nearly all in I'),
 ('Calculated waveform','Settled target at ADC input',f"{sim['target_v']*1e3:.6f} mV complex magnitude at 45 m",'Target-only run with leakage disabled; same settling interval'),
 ('Calculated budget','Leakage analytical channel level',f"{sim['results']['leakage']['analytical_channel_dbv']:.6f} dBV = {sim['results']['leakage']['analytical_channel_v']:.6f} V",'Metadata convention, NOT the sampled DC voltage; 2 dB filter-loss discrepancy'),
 ('Calculated waveform','Actual simulator ADC I output',f"{sim['results']['combined']['adc_i_min_v']:.6f} to {sim['results']['combined']['adc_i_max_v']:.6f} V",'Combined saved waveform, settled interval; well inside the code range'),
 ('Report assumption','DAC correction authority','±0.5 V before assumed ×10 gain; ±5 V ADC-referred','DAC is absent from saved topology; ideal or selected-bit correction is a report extension'),
 ('Report assumption','Leakage delay / phases','0 ns baseline; leakage phase 0°; target phase 80°','Delay slider is an experiment; target phase is not extracted'),
 ('Report assumption','Noise PSDs / flicker / servo','Illustrative masks and levels, listed below','Not fitted to simulator noise; increasing signal levels does not validate those PSDs'),
 ('Report model','Range variation / ADC clipping','Target amplitude ∝1/R²; independent I/Q code clipping','Fixed RCS ideal scaling; no analog compression, noise or filter transients in the overload illustration'),
]
provenance='<section id="simulator-values"><h2>Which values come from the simulator?</h2><p><b>Saved configuration snapshot, not live GUI state.</b> Recomputed on '+sim['captured_date']+' from <code>'+escape(sim['source'])+'</code>, engine '+escape(str(sim['engine_version']))+'. Unsaved GUI changes and alternate scenario overrides are not included. Simulation results are model predictions, not hardware measurements.</p><div class="tablewrap"><table><thead><tr><th>Provenance</th><th>Quantity</th><th>Value</th><th>Meaning / limitation</th></tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+escape(c)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div><p class="note warn"><b>Simulator inconsistency retained explicitly:</b> each IF filter subtracts its 1 dB insertion loss from budget metadata, but does not apply it to waveform samples. Thus the '+f"{sim['results']['leakage']['analytical_channel_v']:.3f}"+' V analytical channel value (RMS convention) and the '+f"{sim['leakage_v']:.3f}"+' V settled waveform are different. This report uses the waveform magnitude, as in the app’s ADC plot. The operating-limit check in the results uses the analytical value × √2 = '+f"{sim['results']['leakage']['analytical_channel_v']*2**.5:.2f}"+' V peak, which is slightly stricter.</p><p>The leakage branch goes from the TX antenna connector to the RX antenna connector, so the antenna gains are not added to it. All main analog plots use ADC-referred volts; the single-target zero-padding panel remains an independent normalized experiment.</p><details><summary>Reproducible snapshot</summary><p>Configuration SHA-256: <code>'+sim['configuration_sha256']+'</code>. The source file <code>Reports/leakage/simulator-snapshot.json</code> stores block parameters, separated-run results, and waveform-source hashes. <code>extract-simulator.py</code> reproduces it without editing the saved configuration.</p></details></section>'
bundle = (assets / 'plotly-2.27.0.min.js').read_text(encoding='utf-8')
mathjax = (assets / 'tex-svg-3.2.2.js').read_text(encoding='utf-8')
assert '</script' not in code.lower()
html = template.replace('/* PLOTLY_BUNDLE */', bundle.replace('</script', r'<\/script')).replace('/* MATHJAX_BUNDLE */', mathjax.replace('</script', r'<\/script')).replace('/* REPORT_CODE */', code)
tx=sim['results']['leakage']['path_dbm']['tx_coupler']
isolation_rows=''
for iso in (15,20,25,30,35,40):
 v=sim['leakage_v']*10**((sim['leakage_loss_db']-iso)/20)
 share=100*v/sim['adc_peak_v']
 isolation_rows+=f"<tr><td>{iso} dB{' (saved value)' if iso==sim['leakage_loss_db'] else ''}</td><td>{tx-iso:.1f} dBm".replace('-','−')+f"</td><td>{v:.2f} V</td><td>{share:.0f}%{' · overload' if share>100 else ''}</td></tr>"
html = html.replace('<!-- ISOLATION_TABLE -->',isolation_rows)
html = html.replace('/* SIMULATOR_SNAPSHOT */',json.dumps(sim,allow_nan=False)).replace('<!-- SIMULATOR_PROVENANCE -->',provenance)
output = assets.parent / 'TX-RX Leakage Explained.html'
output.write_text(html, encoding='utf-8')
subprocess.run(['node', str(assets / 'check-dom.cjs'), '--previews'], check=True)
destination = assets.parents[1] / 'Notes/FunRad/Reports/leakage.interactive.htm'
destination.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(output, destination)
print(destination)
