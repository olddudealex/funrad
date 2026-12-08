"""Revised εr=4.8 study; one memory-heavy FEM job at a time.

Old cases retain their parameters and source snapshots. This command runs only
the replacement study, without reinterpreting historical defaults.
"""
import subprocess
import sys
from pathlib import Path

HERE=Path(__file__).parent
CASES=[
    ('wide_p3p7',['--port-width','3.7','--points','11','--images']),
    ('wide_p5p0_pec',['--port-width','5.0','--lossless','--uncapped','--points','1']),
    ('wide_p5p0',['--port-width','5.0','--points','11','--images']),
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
