"""What Kapton tape on the comb coupler should do, and what the VNA would show. No EM solve.

The simulated change of the whole 4-port (tape minus no tape, same mesh) is added to the measured
December core. The measured launches, load B and receiver are then put around it again.
Run from Frontend/emerge: python -m reports.coupler_tape. It writes numbers only, never a note.
"""
import json
import numpy as np
from .coupler_core import DEST, add_fixture, file_ratio, load_a, observe, read, terms
from .coupler_deembed import ROOT

RESULTS = ROOT/'Frontend/emerge/half_wave/results/comb_tape'
CASES = ('left', 'combs', 'combs_bridged', 'middle', 'all')
F0 = 5.8


def db(x):
    return float(20*np.log10(abs(x)))


def simulated(case, mesh):
    data = np.load(RESULTS/f'{case}_{mesh}.npz')
    meta = json.loads((RESULTS/f'{case}_{mesh}.json').read_text(encoding='utf-8'))
    return data['Smat50'][int(np.argmin(abs(data['f']-F0*1e9)))], meta


def describe(s):
    even, odd = s[1, 0]+s[1, 2], s[1, 0]-s[1, 2]
    return dict(coupling_dB=db(s[2, 0]), isolation_dB=db(s[3, 0]), directivity_dB=db(s[2, 0])-db(s[3, 0]), through_dB=db(s[1, 0]),
                even_minus_odd_deg=float(np.degrees(np.angle(even/odd))), ratio=[(s[3, 0]/s[2, 0]).real, (s[3, 0]/s[2, 0]).imag])


def measured():
    z = np.load(DEST/'core_extraction.npz')
    i = int(np.argmin(abs(z['f']-F0)))
    fa, ga = load_a()
    ga = ga[np.argmin(abs(fa-F0))]
    return {b: dict(core=z[f'{b}_all_core'][i], launch=terms(z['all_params'][i])[:4], ga=ga, gb=z[f'{b}_loadB'][i],
                    receiver=z[f'{b}_receiver'][i], configs=read(b)[1]) for b in 'HV'}


def through_vna(core, m):
    """S41 and S31 as they stand in the files (S21 delay already corrected), all four inputs."""
    network = add_fixture(core, *m['launch'])
    y = observe(network, m['receiver'], m['configs'], m['ga'], m['gb'])
    ratio, _ = file_ratio(m['configs'], y[None])
    n = next(k for k, c in enumerate(m['configs']) if c[0] == 0 and c[1] == 3)
    return y[n, 1], -db(ratio[0, 0]), db(network[2, 0])-db(network[3, 0])


def evaluate(mesh):
    base, meta = simulated('none', mesh)
    out = dict(tetrahedra=meta['tetrahedra'], none=describe(base), cases={}, boards={})
    boards = measured()
    for b, m in boards.items():
        s41, raw, plain = through_vna(m['core'], m)
        out['boards'][b] = dict(none=dict(core_D_dB=db(m['core'][2, 0])-db(m['core'][3, 0]), file_S41=abs(s41), file_D_dB=raw))
    for case in CASES:
        if not (RESULTS/f'{case}_{mesh}.json').exists():
            continue
        s, other = simulated(case, mesh)
        assert other['mesh_sha256'] == meta['mesh_sha256'], 'different meshes'
        change = s-base
        out['cases'][case] = dict(**describe(s), S41_change=abs(change[3, 0]), S41_change_deg=float(np.degrees(np.angle(change[3, 0]))),
                                  S31_change=abs(change[2, 0]))
        for b, m in boards.items():
            before, core = through_vna(m['core'], m)[0], m['core']+change
            s41, raw, _ = through_vna(core, m)
            out['boards'][b][case] = dict(core_D_dB=db(core[2, 0])-db(core[3, 0]), file_S41=abs(s41), file_D_dB=raw, file_S41_change=abs(s41-before))
    return out


def main():
    result = {m: evaluate(m) for m in ('comb_coarse', 'comb', 'comb_fine') if (RESULTS/f'none_{m}.json').exists()}
    (DEST/'tape_prediction.json').write_text(json.dumps(result, indent=1, default=float)+'\n', encoding='utf-8')
    short = lambda d: {k: round(float(v), 4 if 'S' in k else 2) for k, v in d.items() if np.ndim(v) == 0}
    for m, r in result.items():
        print('##', m, r['tetrahedra'], '\nnone', short(r['none']))
        for c, v in r['cases'].items():
            print(c, short(v))
        for b, v in r['boards'].items():
            for c, w in v.items():
                print('board', b, c, short(w))


if __name__ == '__main__':
    main()
