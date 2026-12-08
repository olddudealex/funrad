"""Horizontal/vertical coupon comparison with explicit termination/session limits."""
from urllib.parse import quote
import numpy as np
import matplotlib.pyplot as plt

from coupon_10mm.report_revb_measurements import load, db


def compare_vertical_coupler(measurements, out, f, sf, nominal, horizontal):
    folder = measurements/'coupler_coupon_revB_7628_vertical'
    names = dict(S21='S21_(loads_3b_4c).s2p', S31='S31_(loads_2b_4c).s2p',
                 S41='S41_(loads_2b_3c).s2p', S31_a='S31_(loads_2a_4c).s2p',
                 S41_a='S41_(loads_2a_3c).s2p')
    values, sources = {}, []
    for key, name in names.items():
        path = folder/name
        vf, data = load(path)
        assert np.array_equal(vf, f) and data.shape == (1001, 4)
        assert np.all(data[:, 2:] == 0)  # Not measured reverse S-parameters.
        values[key] = db(data[:, 1])
        sources.append(path)
    directivity = values['S31']-values['S41']
    directivity_a = values['S31_a']-values['S41_a']
    h_isolation = np.array([db(horizontal[k]) for k in ['ab', 'ab2', 'cb', 'ac', 'ac2', 'ac3']])
    h_directivity = db(horizontal['S31'])[None, :]-h_isolation
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), constrained_layout=True)
    for ax, key, column in zip(axes.flat, ['S21', 'S31', 'S41'], [1, 2, 3]):
        if key == 'S21':
            ax.plot(f, db(horizontal['S21']), color='#0072b2', lw=1, label='Horizontal: P3=b/P4=c (November)')
        elif key == 'S31':
            ax.plot(f, db(horizontal['S31']), color='#0072b2', lw=1, label='Horizontal: P2=a/P4=c')
            envelope = np.array([db(horizontal[k]) for k in ['S31', 'S31repeat', 'S31ab']])
            ax.fill_between(f, envelope.min(axis=0), envelope.max(axis=0), color='#0072b2', alpha=.12,
                            label='Horizontal coupling repeats / load swap')
        else:
            ax.fill_between(f, h_isolation.min(axis=0), h_isolation.max(axis=0), color='#0072b2', alpha=.18,
                            label='Horizontal: all fully tightened load/repeat traces')
            ax.plot(f, db(horizontal['ac']), color='#0072b2', lw=.9, label='Horizontal reference: P2=a/P3=c')
        ax.plot(f, values[key], color='#d55e00', lw=1.1,
                label='Vertical (December): '+{'S21':'P3=b/P4=c', 'S31':'P2=b/P4=c', 'S41':'P2=b/P3=c'}[key])
        if key in ['S31', 'S41']:
            ax.plot(f, values[key+'_a'], color='#009e73', lw=1.2,
                    label='Vertical: '+{'S31':'P2=a/P4=c', 'S41':'P2=a/P3=c'}[key])
        ax.plot(sf, nominal[:, column], 'o--', color='#333333', ms=3, lw=1.1, label='Nominal FEM core; matched ports')
        ax.set_title({'S21':'Through transmission', 'S31':'Coupled output', 'S41':'Isolated output'}[key])
        ax.set_ylabel(key+' (dB)')
    ax = axes[1, 1]
    ax.fill_between(f, h_directivity.min(axis=0), h_directivity.max(axis=0), color='#0072b2', alpha=.18,
                    label='Horizontal: one S31 / each tight S41 trace')
    ax.plot(f, db(horizontal['S31'])-db(horizontal['ac']), color='#0072b2', lw=.9,
            label='Horizontal reference: P2=a, other load=c')
    ax.plot(f, directivity, color='#d55e00', lw=1.1, label='Vertical: P2=b, other load=c')
    ax.plot(f, directivity_a, color='#009e73', lw=1.2, label='Vertical: P2=a, other load=c')
    ax.plot(sf, nominal[:, 2]-nominal[:, 3], 'o--', color='#333333', ms=3, lw=1.1, label='Nominal FEM core')
    ax.set(title='Apparent directivity', ylabel='S31 − S41 (dB)')
    for ax in axes.flat:
        ax.axvspan(5.725, 5.875, color='#dddddd', alpha=.2)
        ax.axvline(5.8, color='#aaaaaa', ls=':', lw=.8)
        ax.set(xlabel='Frequency (GHz)', xlim=(5.3, 6.3))
        ax.grid(alpha=.25)
        ax.legend(fontsize=7.4)
    fig.suptitle('Revision B coupler: horizontal versus vertical\n'
                 'Different sessions and load arrangements; historic a/b/c physical identities are not confirmed')
    fig.savefig(out/'vertical_orientation.png', dpi=170)
    plt.close(fig)
    centre = int(np.argmin(abs(f-5.8)))
    band = (f>=5.725)&(f<=5.875)
    stats = {key: dict(at_5p8GHz_dB=float(y[centre]), median_dB=float(np.median(y)),
                      min_dB=float(y.min()), max_dB=float(y.max())) for key, y in values.items()}
    stats['apparent_directivity'] = dict(at_5p8GHz_dB=float(directivity[centre]),
        min_5p3to6p3GHz_dB=float(directivity.min()), max_5p3to6p3GHz_dB=float(directivity.max()),
        min_5p725to5p875GHz_dB=float(directivity[band].min()))
    stats['apparent_directivity_load_a'] = dict(at_5p8GHz_dB=float(directivity_a[centre]),
        min_5p3to6p3GHz_dB=float(directivity_a.min()), max_5p3to6p3GHz_dB=float(directivity_a.max()),
        min_5p725to5p875GHz_dB=float(directivity_a[band].min()))
    stats['load_a_minus_b_5p8GHz_dB'] = dict(
        S31=float(values['S31_a'][centre]-values['S31'][centre]),
        S41=float(values['S41_a'][centre]-values['S41'][centre]),
        apparent_directivity=float(directivity_a[centre]-directivity[centre]))
    summary = dict(vertical=stats, load_identity_status='Names copied from files; mapping to November physical loads unconfirmed',
                   limitations=['Different calibration sessions', 'Different P2/P3/P4 terminations',
                                'No external-termination vertical S11 or current individual load files supplied',
                                'No new or orientation-dependent FEM solve'],
                   frequencies_GHz=f.tolist(), vertical_S_dB={k:v.tolist() for k,v in values.items()},
                   vertical_apparent_directivity_dB=directivity.tolist(),
                   vertical_apparent_directivity_load_a_dB=directivity_a.tolist())
    rows='\n'.join(f'| [{name}](../Coupon/measurements/coupler_coupon_revB_7628_vertical/{quote(name, safe="")}) | '
                   f'{dict(S21="P3=b/P4=c", S31="P2=b/P4=c", S41="P2=b/P3=c", S31_a="P2=a/P4=c", S41_a="P2=a/P3=c")[key]} |'
                   for key,name in names.items())
    section=rf'''## 6. Vertical coupler — added December 6

![Vertical versus horizontal coupler responses and nominal simulation](assets/measurements/vertical_orientation.png)

**Changing the port-2 termination from b to a improves isolation modestly, while coupling stays almost unchanged.** At 5.8 GHz, the new load-a measurements give **S31={stats['S31_a']['at_5p8GHz_dB']:.2f} dB**, **S41={stats['S41_a']['at_5p8GHz_dB']:.2f} dB**, and **{directivity_a[centre]:.2f} dB apparent directivity**. With b, the values were **{stats['S31']['at_5p8GHz_dB']:.2f} / {stats['S41']['at_5p8GHz_dB']:.2f} dB**, giving **{directivity[centre]:.2f} dB directivity**. Green curves show load a; orange curves retain load b.

Thus swapping b → a changes coupling by only **{abs(stats['load_a_minus_b_5p8GHz_dB']['S31']):.2f} dB** and improves isolation by **{abs(stats['load_a_minus_b_5p8GHz_dB']['S41']):.2f} dB** at 5.8 GHz. Across the shaded **5.725–5.875 GHz** band, minimum directivity improves from **{directivity[band].min():.2f} to {directivity_a[band].min():.2f} dB**. The unchanged through trace is **S21={stats['S21']['at_5p8GHz_dB']:.2f} dB at 5.8 GHz**, measured with P3=b/P4=c.

Transmission and coupling remain similar to the horizontal coupon. Blue envelopes contain its fully tightened load/reconnection traces; the directivity envelope reuses the original horizontal S31 with each S41 trace. They show the earlier spread, rather than a statistical uncertainty interval.

The letters follow the filenames; their mapping to November's physical loads is still unconfirmed, so the historical load-S11 files are not used to correct the new curves. The nominal FEM core is reused unchanged. The horizontal and vertical straight lines also behave similarly; see [[../Coupon/12_LINE_PARAMETERS_AND_MASK|report 12]].

Only forward transmission from the five two-port files is used. No separate externally terminated vertical S11 was supplied, so the existing input-match comparison is unchanged.

| Vertical raw file | External terminations, as labelled |
|---|---|
{rows}

**Verdict:** load b contributes to the poorer isolation, but replacing it with a does not recover the simulated directivity. The vertical coupon still gives only about **11 dB at 5.8 GHz** with this load-a arrangement. The remaining gap involves the assembled coupler and setup, rather than load b alone.

'''
    return section, summary, sources
