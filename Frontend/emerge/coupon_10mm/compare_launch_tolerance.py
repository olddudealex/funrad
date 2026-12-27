"""Final launch (L2 opening 2.0 x 5.65 mm, rough copper and nickel, Dk 4.5) with one change at a time.

From Frontend/emerge: python -m coupon_10mm.compare_launch_tolerance
Reads saved results only. S22 is seen from the track at the pad centre and refers to that track's own impedance.
"""
import json
import numpy as np
from .launch_extraction import C0, HERE, PAD_CENTRE_LENGTH, extract, saved

CASES = {"today's launch": ('refined', '_half', ''), "today's launch, connector 0.2 mm too far out": ('refined', '_half', '_gap0p3'),
         'as designed': ('refined', '_half', ''), 'finer mesh': ('finer', '_half', ''), 'copper 25 um narrower': ('refined', '_half', '_etch0p0125'),
         'connector 0.2 mm too far out': ('refined', '_half', '_gap0p3'), 'connector 0.15 mm sideways': ('refined', '', '_side0p15')}


def launch(name):
    level, half, tag = CASES[name]
    size, ground = ('2.8x4.8', '') if name.startswith('today') else ('2x5.65', '_ground0p5')
    stem = f'result_coax_open_{size}mm_launch5_mesh_{level}'
    names = [f'{x}_stitched{ground}{half}{tag}_rough' for x in ('', '_plus7mm')]
    (f, short), (_, long) = (saved(n, stem) for n in names)
    r = extract(f, short, long, PAD_CENTRE_LENGTH, PAD_CENTRE_LENGTH+.007)
    r['tetrahedra'] = json.loads((HERE/f'{stem}{names[0]}.json').read_text(encoding='utf-8'))['tetrahedra']
    return r


def db(x):
    return 20*np.log10(np.abs(x))


def main():
    base = launch('as designed')
    for name in CASES:
        r = launch(name)
        z, k = r['S22'], 2
        eps = (r['gamma'][k].imag*C0/(2*np.pi*r['f'][k]))**2
        print(f"{name:44s} S22 {z[k].real:+.4f}{z[k].imag:+.4f}j {db(z[k]):6.1f} dB, worst {db(z).max():.1f} | change {abs(z-base['S22'])[k]:.4f}, max {abs(z-base['S22']).max():.4f}"
              f" | S11 {db(r['S11'][k]):.1f}, worst {db(r['S11']).max():.1f} | S21 {db(r['S21'][k]):.3f} | eps {eps:.3f} loss {r['gamma'][k].real*.08686:.2f} dB/cm | {r['tetrahedra']}")


if __name__ == '__main__':
    main()
