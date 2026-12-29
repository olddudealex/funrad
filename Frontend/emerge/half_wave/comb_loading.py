"""Conditional measured-load calculation and passive launch-mismatch sensitivity.

No launch parameters are fitted to coupler isolation. Missing reverse VNA data
are never replaced by zero. The phase ensemble is a sensitivity sample, not a
confidence interval or a rigorous worst-case bound.
"""
import hashlib
import json
import numpy as np
import matplotlib.pyplot as plt
from . import plots as p
from .analytical import db
from coupon_10mm.report_revb_measurements import load
from coupon_10mm.report_line_parameters import derive


def attach(core, transmission, rho, phases):
    """Four lossless reciprocal reflectors followed by matched lossy feeds."""
    r = rho*np.exp(1j*phases)
    # Each interface is unitary: [r, sqrt(1-rho²); sqrt(1-rho²), -r*].
    outer = r
    inner = -r.conj()*transmission**2
    t = np.sqrt(1-rho*rho)*transmission
    eye = np.eye(4)
    return np.diag(outer)+t[:, None]*np.linalg.solve(
        eye-core*inner[None, :], core)*t[None, :]


def transfer(s, output, loads):
    ports = [i for i in range(1, 4) if i != output]
    g = np.diag(loads)
    return s[output, 0]+s[output, ports]@g@np.linalg.solve(
        np.eye(2)-s[np.ix_(ports, ports)]@g, s[ports, 0])


def section(case):
    f, core, _ = p.load(case)
    root = p.VAULT/'Frontend/Coupon/measurements'
    h = root/'coupler_coupon_revB_7628_horizontal'
    prefix = 'coupon_revB_7628_horizontal_'
    files = [root/(prefix+'10mm_5.3_6.3GHz_nanoVNA.s2p'),
             root/(prefix+'90mm_5.3_6.3GHz_nanoVNA.s2p')]
    short, long = [load(x) for x in files]
    propagation = derive(long, short, .080, 3)
    mf = short[0]
    interp = lambda y: np.interp(f, mf, y.real)+1j*np.interp(f, mf, y.imag)
    # Same empirical pair-transfer budget as the earlier measurement report.
    extra = 2*25.8236551084-14.8
    exponent = (-propagation['attenuation']*np.log(10)/20
                +1j*propagation['phase']/80)*extra
    pair = interp(short[1][:, 1]*np.exp(exponent))
    t = np.sqrt(abs(pair))*np.exp(.5j*np.unwrap(np.angle(pair)))
    assert np.max(abs(t)) <= 1
    gamma = {}
    for name in 'abc':
        file = h/f'S11_load_{name}.s1p'; files.append(file)
        lf, ls = load(file)
        gamma[name] = np.interp(f, lf, ls[:, 0].real)+1j*np.interp(f, lf, ls[:, 0].imag)
    # Fixed independent phases per interface across this narrow band; no fitting.
    phases = np.random.default_rng(20261206).uniform(-np.pi, np.pi, (512, 4))
    rows = {}; centre = int(np.argmin(abs(f-5.8)))
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))
    fig2, ax2 = plt.subplots(figsize=(8, 4.5))
    for ax, names in zip(axes, ['ab', 'cb', 'ac']):
        base = []
        for i, s in enumerate(core):
            net = attach(s, np.repeat(t[i], 4), 0, np.zeros(4))
            assert np.allclose(net, pair[i]*s)
            base.append(transfer(net, 3, [gamma[names[0]][i], gamma[names[1]][i]]))
        ax.plot(f, db(base), 'o--', color='black', label='Measured loads; matched launches')
        filename = {'ab':'S41_(loads_2a_3b).s2p', 'cb':'S41_(loads_2c_3b).s2p',
                    'ac':'S41_(loads_2a_3c-tightened-fully).s2p'}[names]
        file = h/filename; files.append(file); qf, qs = load(file)
        mask = (qf >= f[0]) & (qf <= f[-1])
        ax.plot(qf[mask], db(qs[mask, 1]), color='#0072b2', label='Recorded coupon')
        rows[names] = {'matched_launch_S41_dB': float(db(base)[centre])}
        for rl, color in [(25, '#009e73'), (20, '#e69f00'), (15, '#cc79a7'), (10, '#d55e00')]:
            results = np.empty((len(phases), len(f)), complex)
            directivity = np.empty_like(results.real)
            for j, phase in enumerate(phases):
                for i, s in enumerate(core):
                    net = attach(s, np.repeat(t[i], 4), 10**(-rl/20), phase)
                    assert np.linalg.svd(net, compute_uv=False)[0] <= 1+1e-10
                    results[j, i] = transfer(net, 3, [gamma[names[0]][i], gamma[names[1]][i]])
                    coupled = transfer(net, 2, [gamma[names[0]][i], gamma['c'][i]])
                    directivity[j, i] = db(coupled)-db(results[j, i])
            y = db(results); lo, hi = y.min(axis=0), y.max(axis=0)
            ax.fill_between(f, lo, hi, color=color, alpha=.12)
            ax.plot(f, hi, color=color, lw=1, label=f'Launch RL {rl} dB: sampled range')
            rows[names][str(rl)] = dict(S41_sampled_range_dB=[float(lo[centre]), float(hi[centre])],
                apparent_D_sampled_range_dB=[float(directivity[:, centre].min()), float(directivity[:, centre].max())],
                apparent_D_median_dB=float(np.median(directivity[:, centre])))
            if names == 'ac':
                ax2.plot(f, directivity.min(axis=0), '--', color=color, lw=1)
                ax2.plot(f, np.median(directivity, axis=0), color=color, label=f'Launch RL {rl} dB')
        ax.set(xlabel='Frequency (GHz)', ylabel='S41 (dB)', title=f'P2={names[0]}, P3={names[1]}', ylim=(-65, -20))
        ax.legend(fontsize=6, loc='lower left')
    fig.suptitle('Updated comb + empirical feed loss/phase + measured loads + passive mismatched launches')
    p.save(fig, 'comb_loaded_isolation')
    ax2.plot(f, db(core[:, 2, 0])-db(core[:, 3, 0]), 'k--', label='Matched FEM core')
    ax2.set(xlabel='Frequency (GHz)', ylabel='Apparent D (dB)', ylim=(0, 35),
            title='a/c loads: solid = phase-sample median; dashed = lowest sample')
    ax2.legend(fontsize=8, loc='lower left'); p.save(fig2, 'comb_loaded_directivity')
    summary = dict(centre_GHz=5.8, cases=rows, phase_samples=512, seed=20261206,
                   calibration='Load a assumed ideal; a is not independently characterized',
                   model='Passive reciprocal interface, identical loss budget, independent constant interface phases',
                   source_sha256={str(x.relative_to(p.VAULT)): hashlib.sha256(x.read_bytes()).hexdigest() for x in files})
    (p.ASSETS/'comb_loading_metrics.json').write_text(json.dumps(summary, indent=2)+'\n')
    return rf'''### Connector and load mismatch

![Loaded isolation and launch-mismatch sensitivity](assets/half_wave/comb_loaded_isolation.png)

The black curves use the **new comb FEM**, the measured complex load reflections, and the same empirical feed loss/phase budget as the [coupon analysis](Archive/Coupler%20Measurement%20Comparison.md): the 10 mm transmission plus 36.85 mm extra route, with propagation extracted from 90/10 mm. With matched launches, the predicted S41 at 5.8 GHz is **{rows['ab']['matched_launch_S41_dB']:.2f} dB (a/b)** and **{rows['ac']['matched_launch_S41_dB']:.2f} dB (a/c)**. Load a was the calibration standard: these calculations assume it is ideal.

The coloured bands add **nonideal connector/launch matching**. Each of four interfaces is passive and reciprocal, with return loss 10, 15, 20 or 25 dB. For each level, 512 fixed-seed combinations of independent interface phases are evaluated, including all repeated reflections. These are sensitivity cases, **not extracted connector parameters or confidence intervals**. No phase is fitted to the coupler measurements. Return loss refers to one model interface, not the measured return loss of a two-launch coupon.

For interface reflection $r=\rho e^{{j\phi}}$, the lossless mismatch and following matched feed $u$ give

$$
E=\begin{{bmatrix}}r & \sqrt{{1-\rho^2}}u\\ \sqrt{{1-\rho^2}}u & -r^*u^2\end{{bmatrix}},\qquad \rho=10^{{-RL/20}}.
$$

The feed budget already contains measured launch insertion loss; adding this interface is an extra mismatch sensitivity, not a unique decomposition of that measurement. The connector-inclusive coupon FEM contains both launches together; neither it nor the incomplete measured reverse parameters uniquely determines four individual launch networks.

![Directivity sensitivity with the measured a/c load arrangement](assets/half_wave/comb_loaded_directivity.png)

Here coupling is calculated with P2=a/P4=c and isolation with P2=a/P3=c, matching the recording arrangements. For each assembled four-port $S$, unused ports $B$ are terminated through

$$
\widetilde S_{{k1}}=S_{{k1}}+S_{{kB}}\Gamma_B(I-S_{{BB}}\Gamma_B)^{{-1}}S_{{B1}}.
$$

At 5.8 GHz, **20 dB interface return loss** gives an a/c apparent-D phase-sample median of **{rows['ac']['20']['apparent_D_median_dB']:.1f} dB**, with some cases as low as **{rows['ac']['20']['apparent_D_sampled_range_dB'][0]:.1f} dB**. Each interface reflects only 1% of incident power. Deep improvements at other phases are cancellation, not a robust design gain; the plot concentrates on the median and degraded cases.

**Launch reflections can spoil or improve the cancellation; ordinary matched loss cannot do that.** The plots quantify that sensitivity without claiming to identify the actual connector errors. VNA source/receiver mismatch remains excluded. [Model values and source hashes](assets/half_wave/comb_loading_metrics.json).

'''
