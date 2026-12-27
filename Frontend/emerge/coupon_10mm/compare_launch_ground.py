"""One simulated launch for each top-ground variant, against today's launch.

From Frontend/emerge: python -m coupon_10mm.compare_launch_ground
Reads saved results only. Every launch comes from its own +0 / +7 mm pair;
all variants are half models (--half), checked against the full model.
S22 (e11) is the reflection seen from the track, at the pad centre.
"""
import numpy as np
from .launch_extraction import HERE, PAD_CENTRE_LENGTH, extract, saved

STEM = 'result_coax_open_{:g}x{:g}mm_launch5_mesh_refined_er4p8'


def variants():
    """(opening width, opening length, gap) of every solved +0 / +7 mm pair."""
    found = []
    for path in HERE.glob('result_coax_open_*mm_launch5_mesh_refined_er4p8_stitched_ground*_half.npz'):
        opening, gap = path.stem.split('open_')[1].split('mm')[0], path.stem.split('_ground')[1].removesuffix('_half')
        if path.with_name(path.name.replace('_stitched', '_plus7mm_stitched')).exists():
            found.append((*map(float, opening.split('x')), float(gap.replace('p', '.'))))
    return sorted(found)


def launch(width=None, length=None, gap=None):
    if width is None:                                 # today's launch, full model, same five frequencies
        (f, short), (_, long) = saved(), saved('_plus7mm_stitched')
        keep = [np.argmin(abs(f-hz)) for hz in (5.4e9, 5.6e9, 5.8e9, 6e9, 6.2e9)]
        f, short, long = f[keep], short[keep], long[keep]
    else:
        stem, tail = STEM.format(width, length), (f'_ground{gap:g}'.replace('.', 'p') if gap else '')+'_half'
        f, short = saved('_stitched'+tail, stem)
        _, long = saved('_plus7mm_stitched'+tail, stem)
    result = extract(f, short, long, PAD_CENTRE_LENGTH, PAD_CENTRE_LENGTH+.007)
    result['coupon'] = short
    return result


def db(x):
    return 20*np.log10(np.abs(x))


def main():
    rows = [('today, full model', launch()), ('today, half model', launch(2.8, 4.8))]
    rows += [(f'opening {w:g}x{l:g}, gap {g:g}', launch(w, l, g)) for w, l, g in variants()]
    for name, r in rows:
        eps = (r['gamma'].imag*299792458/(2*np.pi*r['f']))**2
        print(name)
        print('  S22 launch, dB ', np.round(db(r['S22']), 1), ' phase', np.round(np.degrees(np.angle(r['S22']))))
        print('  S11 launch, dB ', np.round(db(r['S11']), 1), ' S21, dB', np.round(db(r['S21']), 2))
        print('  10 mm coupon S11', np.round(db(r['coupon'][:, 0]), 1), ' track eps_eff', np.round(eps, 3))


if __name__ == '__main__':
    main()
