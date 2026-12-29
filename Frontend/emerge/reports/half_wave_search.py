"""Where does each half-wave run have its best directivity? Helps to choose the next length. No EM solve.

Run from Frontend/emerge: python -m reports.half_wave_search [RUN ...]
"""
import json
import sys
import numpy as np
from .half_wave_report import BAND, F0, RESULTS, db, interpolate, solved


def row(files):
    """Peak frequency, coupling at 5.8 GHz and lowest directivity in the band for the runs of one geometry."""
    f, s = solved(files)
    g = np.linspace(5.2, 6.4, 1201)
    z = interpolate(f, s, g)
    d = db(z[:, 3, 0])-db(z[:, 2, 0])
    at, band = interpolate(f, s, np.array([F0]))[0], interpolate(f, s, BAND)
    db_band = db(band[:, 3, 0])-db(band[:, 2, 0])
    return dict(peak_GHz=float(g[np.argmax(d)]), coupling_dB=float(db(at[3, 0])), D_dB=float(db(at[3, 0])-db(at[2, 0])),
                D_band_dB=[float(db_band.min()), float(db_band.max())], through_dB=float(db(at[1, 0])), S11_dB=float(db(at[0, 0])),
                extrapolated=bool(BAND[0] < f.min()-1e-6 or BAND[-1] > f.max()+1e-6))


def main():
    names = sys.argv[1:] or sorted(p.stem for p in (RESULTS/'plain').glob('*.json') if not p.stem.startswith('comb'))
    for n in names:
        m = json.loads((RESULTS/f'plain/{n}.json').read_text(encoding='utf-8'))
        r = row([f'plain/{n}'])
        print(n, {k: m['solved_mm'][k] for k in ('gap', 'length', 'width')}, 'Dk', m['Dk'], {k: np.round(v, 2).tolist() if not isinstance(v, bool) else v for k, v in r.items()})


if __name__ == '__main__':
    main()
