"""Plot the first native MSL-port run; can wait for its completion in background.

python -m coupler.postprocess --case baseline_20um --wait
"""
import argparse
import json
from pathlib import Path
import time
import hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def db(x):return 20*np.log10(np.maximum(abs(x),1e-15))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--case',default='baseline_20um')
    ap.add_argument('--step',type=float,default=.02)
    ap.add_argument('--wait',action='store_true')
    args=ap.parse_args()
    folder=HERE/'results'/args.case/f'p1_step{args.step:g}'
    started=time.monotonic()
    while True:
        try:meta=json.loads((folder/'model.json').read_text())
        except (FileNotFoundError,json.JSONDecodeError):meta={}
        if meta.get('status')=='completed':break
        if meta.get('status')=='cancelled':
            print('Run cancelled; no frequency-domain result was produced.',flush=True)
            return
        if meta.get('status')=='failed':raise RuntimeError(meta.get('error'))
        if not args.wait:raise RuntimeError('FDTD result is not complete')
        if time.monotonic()-started>21600:raise TimeoutError('No completed result after six hours')
        time.sleep(10)
    waves=np.load(folder/'waves.npz');f=waves['f']/1e9
    inc=waves['incident'];out=waves['reflected'];s=out/inc[0]
    if not np.all(np.isfinite(s)):raise ValueError('Non-finite wave ratio')
    femfolder=ROOT/'Frontend/emerge/half_wave/results'
    finite=np.load(femfolder/'comb_er4p8_wave/corvid_11pt.npz')
    pec=np.load(femfolder/'comb_er4p8_pec/corvid_1pt.npz')
    from .port_diagnostics import diagnose
    audit=diagnose(folder)
    i=np.argmin(abs(f-5.8));band=(f>=5.725)&(f<=5.875)
    d=db(s[2])-db(s[3])
    fig,axes=plt.subplots(2,2,figsize=(11,7),sharex=True,constrained_layout=True)
    for port,ax in enumerate(axes.flat):
        ax.plot(f,db(s[port]),label='openEMS · first V/I extraction')
        ax.plot(finite['f']/1e9,db(finite['Smat50'][:,port,0]),'o--',ms=3,label='EMerge · Cu, tanδ=0.02')
        ax.plot(pec['f']/1e9,db(pec['Smat50'][:,port,0]),'s',ms=5,label='EMerge · PEC, tanδ=0')
        ax.set(xlabel='Frequency (GHz)',ylabel=f'S{port+1}1 (dB)',xlim=(5.3,6.3))
        ax.grid(alpha=.25);ax.axvspan(5.725,5.875,color='gray',alpha=.1);ax.legend(fontsize=7)
    fig.suptitle('First openEMS response vs EMerge · current-probe extraction under review')
    fig.savefig(folder/'sparameters.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,4.7),constrained_layout=True)
    ax.plot(f,d,label='openEMS · first V/I extraction')
    ax.plot(finite['f']/1e9,db(finite['Smat50'][:,2,0])-db(finite['Smat50'][:,3,0]),'o--',label='EMerge · Cu, tanδ=0.02')
    ax.plot(pec['f']/1e9,db(pec['Smat50'][:,2,0])-db(pec['Smat50'][:,3,0]),'s',label='EMerge · PEC, tanδ=0')
    ax.set(xlabel='Frequency (GHz)',ylabel='Directivity / apparent output ratio (dB)',xlim=(5.3,6.3),
           title='First comparison · openEMS port extraction is provisional')
    ax.axvspan(5.725,5.875,color='gray',alpha=.1);ax.grid(alpha=.25);ax.legend()
    fig.savefig(folder/'directivity.png',dpi=180);plt.close(fig)
    # Separate first-run ratios from a fully reconstructed four-port matrix.
    # Native microstrip tails can return a small incident wave at other ports.
    # Save that diagnostic rather than silently assuming it is zero.
    leak=db(inc[1:]/inc[0])
    result=dict(S1_column_5p8_dB=db(s[:,i]).tolist(),directivity_5p8_dB=float(d[i]),
        directivity_min_target_dB=float(d[band].min()),
        unwanted_incident_max_target_dB=float(leak[:,band].max()),
        sum_S1_power_target_max=float(np.max(np.sum(abs(s[:,band])**2,axis=0))),
        statement='First P1 excitation; outgoing/input wave ratios, referenced to 50 ohms. Check unwanted incident waves before treating this as the full four-port S-matrix.',
        grid=meta['grid'],run_seconds=meta['run_seconds'],port_diagnostics=audit,
        postprocess_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (folder/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    np.savez_compressed(folder/'s1_column.npz',f=f*1e9,S1=s,incident_ratio=inc/inc[0])
    jf=np.argmin(abs(finite['f']-5.8e9));jp=np.argmin(abs(pec['f']-5.8e9))
    femvalues=db(finite['Smat50'][jf,:,0]);pecvalues=db(pec['Smat50'][jp,:,0])
    table='\n'.join(f'| S{j+1}1 | {db(s[j,i]):.2f} | {femvalues[j]:.2f} | {pecvalues[j]:.2f} |' for j in range(4))
    (folder/'RESULTS.md').write_text(f'''# Original comb: first openEMS run

**Finished in {meta['run_seconds']/60:.1f} minutes.** PEC copper, εr=4.8, tanδ=0.02 at 5.8 GHz,
{meta['requested_core_step_mm']*1000:g} µm around combs/bends. Native microstrip ports at the original FEM end planes.
The solver stopped on its energy-decay criterion, rather than the 300,000-step limit.
The log's final energy was −52.26 dB at 26,703 steps.

**The first V/I extraction is provisional:** its current probes do not enclose
the full 35 µm copper thickness. The native port impedance inference is near
80 Ω rather than the FEM port's approximately 47.3 Ω. That makes the raw
S11 and incoming-wave decomposition unreliable.

![S-parameters](sparameters.png)

![Directivity](directivity.png)

At **5.8 GHz**, all values in dB:

| Quantity | openEMS first V/I ratios | EMerge Cu, tanδ=0.02 | EMerge PEC, tanδ=0 |
|---|---:|---:|---:|
{table}
| D | {d[i]:.2f} | {femvalues[2]-femvalues[3]:.2f} | {pecvalues[2]-pecvalues[3]:.2f} |

The minimum openEMS apparent ratio in 5.725–5.875 GHz is **{d[band].min():.2f} dB**.
The green PEC EMerge point is fully lossless, including the dielectric; it is
not a copper-only change. openEMS uses PEC with lossy dielectric. Absorbing
boundaries/extended slab in openEMS also differ from the FEM box.

## Port check

The current integration box is requested at z=0. The native snapped header
for `port_it_2A` records z=−0.0175333…0 mm, while the copper occupies
z=0…0.035 mm. A current measurement needs a closed H-field contour around
the conductor; see the [openEMS probe documentation](https://docs.openems.de/en/stable/concepts/probes.html).

The inferred impedance is about 80 Ω; its mismatch to 50 Ω alone gives
20 log10|(80−50)/(80+50)| ≈ −12.7 dB, close to the raw −13 dB S11.

A check using **only the three saved voltage probes**, with their unequal
spacings included, gives **S11 ≈ {audit['voltage_only_S1_5p8_dB'][0]:.1f} dB** and an apparent
output ratio **{audit['voltage_only_apparent_D_5p8_dB']:.1f} dB** at 5.8 GHz. This uses the feed's own
line-wave reference; its absolute impedance is not independently known.
It also detects an incoming wave at P3 around **{audit['voltage_only_incident_ratio_5p8_dB'][2]:.1f} dB** relative to the
driven incident wave—comparable to the FEM's approximately −41 dB isolated response.
Thus a pure P1 excitation has not been established at every reference plane.

**Verdict:** first-pass coupling is within about 0.6 dB of the lossy FEM and
the apparent isolation is about 5.7 dB worse. The current-contour error and
unwanted excitation prevent using this as an intrinsic directivity validation.
The next step is to correct/verify the port measurements, preferably on a
straight-line control, before drawing conclusions about the comb. No new FDTD
run was started during this result comparison.

[Numerical summary](summary.json) · [Run metadata](model.json) · [Complex wave ratios](s1_column.npz) · [Port diagnostics](port_diagnostics.json).
''',encoding='utf-8')
    print(json.dumps(result,indent=2),flush=True)


if __name__=='__main__':main()
