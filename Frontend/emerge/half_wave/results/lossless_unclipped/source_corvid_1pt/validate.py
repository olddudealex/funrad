"""Sequential follow-up cases; never run two memory-heavy FEM jobs together."""
import subprocess
import sys
from pathlib import Path

HERE=Path(__file__).parent
CASES=[
    ('length_13p9_fine',['--length','13.9','--mesh-level','fine','--points','11']),
    ('er4p8',['--length','13.9','--er','4.8','--points','11']),
    ('lossless_truePEC',['--length','13.9','--lossless','--points','11']),
    ('air4mm',['--length','13.9','--air','4.0','--points','3']),
    ('er4p8_length13p5',['--length','13.5','--er','4.8','--points','11','--images']),
]


def main():
    for case,options in CASES:
        points=options[options.index('--points')+1]
        output=HERE/'results'/case/f'corvid_{points}pt.npz'
        if output.exists():
            print('Already completed:',case,flush=True);continue
        print('Starting:',case,flush=True)
        with (HERE/f'{case}.log').open('w',encoding='utf-8') as fp:
            subprocess.run([sys.executable,'-m','half_wave.run',case,'--solve',*options],
                           stdout=fp,stderr=subprocess.STDOUT,check=True)
        print('Completed:',case,flush=True)


if __name__=='__main__':main()
