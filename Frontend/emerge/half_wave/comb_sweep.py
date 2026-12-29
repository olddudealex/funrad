"""The comb coupler at more frequencies: as drawn and smooth, then rough copper with nickel, then thin fingers.

Only the frequencies that are missing next to the existing 5.8 GHz runs are solved, on the same mesh.
From Frontend/emerge, about 2 minutes and 10-16 GB per case:
.\\.venv-emerge3\\Scripts\\python.exe -m half_wave.comb_sweep [CASE ...]
"""
import argparse
from pathlib import Path
from .comb_etched import CASES as FINGERS, builder
from .comb_roughness import solve

OUT = Path(__file__).parent/'results/comb_sweep'
# copper case of comb_roughness, finger shape of comb_etched
CASES = dict(smooth=('smooth4.5', 'drawn'), rough=('rough4.5', 'drawn'), rough_65um=('rough4.5', 'straight65'), rough_75um=('rough4.5', 'straight'))
FREQUENCIES = (5.3, 5.55, 6.05, 6.3)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cases', nargs='*', default=list(CASES), choices=CASES)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for name in args.cases:
        copper, shape = CASES[name]
        options = {} if shape == 'drawn' else dict(builder=builder(shape))
        solve('comb', copper, 'comb', list(FREQUENCIES), name=name, out=OUT, note=dict(fingers_mm=FINGERS[shape]), **options)


if __name__ == '__main__':
    main()
