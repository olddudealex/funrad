"""Numbers for Coupon report 14: does a higher Dk replace rough copper and nickel in the comb coupler?

Run from Frontend/emerge: python -m coupon_10mm.report_roughness_coupler. No EM solve; it does not write the note.
Uses the saved half_wave.comb_roughness results at 5.8 GHz, 50 ohm at every port.
"""
import json
import numpy as np
from .report_paths import HERE, REPORTS

RESULTS = HERE.parent/'half_wave/results/comb_roughness'
MESHES = ('comb_coarse', 'comb', 'comb_fine')


def load(what, case, mesh='comb'):
    name = f'{what}_{case}_{mesh}'
    data = np.load(RESULTS/f'{name}.npz')
    k = int(np.argmin(abs(data['f']-5.8e9)))
    return data['Smat50'][k], json.loads((RESULTS/f'{name}.json').read_text(encoding='utf-8'))


def db(x):
    return float(20*np.log10(abs(x)))


def coupler(case, mesh='comb'):
    s, meta = load('comb', case, mesh)
    even, odd = s[1, 0]+s[1, 2], s[1, 0]-s[1, 2]
    return dict(coupling_dB=db(s[2, 0]), isolation_dB=db(s[3, 0]), directivity_dB=db(s[2, 0])-db(s[3, 0]), through_dB=db(s[1, 0]),
                S41=[float(s[3, 0].real), float(s[3, 0].imag)], even_minus_odd_deg=float(np.degrees(np.angle(even/odd))),
                tetrahedra=meta['tetrahedra'], mesh=meta['mesh_sha256'])


def track(case, short=5, long=9):
    """eps_eff, loss and characteristic impedance of the plain track in the same program."""
    def cascade(s):
        return np.array([[-(s[0, 0]*s[1, 1]-s[0, 1]*s[1, 0]), s[0, 0]], [-s[1, 1], 1]])/s[1, 0]
    a, b = load(short, case)[0], load(long, case)[0]
    g = [np.log(w) for w in np.linalg.eigvals(cascade(b)@np.linalg.inv(cascade(a)))]
    g = np.mean([x if x.imag > 0 else -x for x in g])/(long-short)*1e3
    top = (1+b[0, 0])*(1+b[1, 1])-b[0, 1]*b[1, 0]
    bottom = (1-b[0, 0])*(1-b[1, 1])-b[0, 1]*b[1, 0]
    return dict(eps_eff=float((g.imag*299792458/(2*np.pi*5.8e9))**2), loss_dB_cm=float(g.real*20/np.log(10)/100),
                impedance_ohm=float((50*np.sqrt(top/bottom)).real))


def summary():
    out = dict(track={c: track(c) for c in ('smooth4.753', 'rough4.5', 'smooth4.5')},
               coupler={c: coupler(c) for c in ('smooth4.5', 'foil4.5', 'nickel4.5', 'rough4.5', 'smooth4.753')}, mesh_check={})
    for mesh in MESHES:
        a, b = coupler('smooth4.753', mesh), coupler('rough4.5', mesh)
        assert a['mesh'] == b['mesh']
        out['mesh_check'][mesh] = dict(tetrahedra=a['tetrahedra'], smooth=a, rough=b,
                                       S41_difference=[b['S41'][0]-a['S41'][0], b['S41'][1]-a['S41'][1]],
                                       S41_difference_size=float(np.hypot(b['S41'][0]-a['S41'][0], b['S41'][1]-a['S41'][1])))
    return out


if __name__ == '__main__':
    result = summary()
    (REPORTS/'assets/roughness/coupler_metrics.json').write_text(json.dumps(result, indent=1)+'\n', encoding='utf-8')
    for k, v in result['track'].items():
        print(k, {a: round(b, 4) for a, b in v.items()})
    for k, v in result['coupler'].items():
        print(k, {a: round(b, 2) for a, b in v.items() if isinstance(b, float)})
    for k, v in result['mesh_check'].items():
        print(k, v['tetrahedra'], 'D', round(v['smooth']['directivity_dB'], 1), round(v['rough']['directivity_dB'], 1), 'coupling', round(v['rough']['coupling_dB']-v['smooth']['coupling_dB'], 2),
              'dS41', np.round(np.array(v['S41_difference'])*1e3, 2), round(v['S41_difference_size']*1e3, 2), 'share of coupling dB', round(20*np.log10(v['S41_difference_size'])-v['smooth']['coupling_dB'], 1))
