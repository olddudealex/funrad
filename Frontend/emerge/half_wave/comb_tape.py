"""Polyimide (Kapton) tape on the comb coupler: how much does it change the leakage?

From Frontend/emerge, one run at a time (about 10-16 GB of memory):
.\\.venv-emerge3\\Scripts\\python.exe -m half_wave.comb_tape CASE ... [--mesh-level comb_coarse|comb|comb_fine]
All cases of one mesh level share the same mesh: the tape volume is always there and only its Dk
changes, so a difference between two cases is not mesh noise. Copper as in case 'rough4.5'.
Tape: 25 um film and about 43 um silicone adhesive (3M 5413: about 70 um in total). 3M gives no Dk;
3.1 and tan d 0.01 are assumed for both layers together.
"""
import argparse
from pathlib import Path
import emerge as em
from .comb_etched import CASES as FINGERS, builder
from .comb_roughness import MESHES, solve

OUT = Path(__file__).parent/'results/comb_tape'
COPPER, TAPE, DK, TAND = .035, .068, 3.1, .01
END, HALF_WIDTH = 13.11303607231218, 1.
REGIONS = dict(left=(2.2, 3.75), middle=(3.75, END-3.75), right=(END-3.75, END-2.2))
# regions under tape, and whether the glue fills the 0.1 mm slots or bridges them
CASES = dict(none=((), False), combs=(('left', 'right'), True), combs_bridged=(('left', 'right'), False),
             left=(('left',), True), left_bridged=(('left',), False), all=(('left', 'middle', 'right'), True), middle=(('middle',), True))


def add_tape(case, dk=DK):
    regions, filled = CASES[case]

    def extra():
        for name, (a, b) in REGIONS.items():
            for layer, z, height, on in (('slots', 0, COPPER, filled), ('tape', COPPER, TAPE, True)):
                on = on and name in regions
                box = em.geo.Box((b-a)*1e-3, 2*HALF_WIDTH*1e-3, height*1e-3, position=(a*1e-3, -HALF_WIDTH*1e-3, z*1e-3), name=f'{layer}_{name}')
                box.set_material(em.Material(er=dk if on else 1., tand=TAND if on else 0., name=f'{layer}_{name}')).prio_set(11)
    return extra


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cases', nargs='+', choices=CASES)
    parser.add_argument('--mesh-level', default='comb', choices=MESHES)
    parser.add_argument('--fingers', default='drawn', choices=FINGERS, help='finger shape of comb_etched')
    parser.add_argument('--frequencies', nargs='+', type=float, default=[5.8])
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    shape = {} if args.fingers == 'drawn' else dict(builder=builder(args.fingers))
    tail = '' if args.fingers == 'drawn' else f'_{args.fingers}'
    for case in args.cases:
        solve('comb', 'rough4.5', args.mesh_level, args.frequencies, extra=add_tape(case), name=f'{case}{tail}_{args.mesh_level}', out=OUT, **shape,
              note=dict(tape=case, fingers=args.fingers, tape_Dk=DK, tape_tand=TAND, tape_mm=TAPE, regions_mm=REGIONS, half_width_mm=HALF_WIDTH))


if __name__ == '__main__':
    main()
