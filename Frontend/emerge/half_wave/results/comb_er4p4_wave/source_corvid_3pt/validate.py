"""Revised εr=4.8 study; one memory-heavy FEM job at a time.

Old cases retain their parameters and source snapshots. This command runs only
the replacement study, without reinterpreting historical defaults.
"""
import subprocess
import sys
from pathlib import Path

HERE=Path(__file__).parent
CASES=[
    ('wide_wave_p5p0',['--points','11','--images']),
    ('wide_wave_p3p7',['--port-width','3.7','--points','3']),
    ('wide_wave_edges',['--mesh-level','wave_refined','--points','3','--images']),
    ('wide_wave_portfine',['--mesh-level','wave_port_refined','--points','1']),
    ('wide_wave_longfeed',['--feed','4.5','--points','3']),
    ('wide_wave_er4p7',['--er','4.7','--points','3']),
    ('wide_wave_er4p9',['--er','4.9','--points','3']),
    ('wide_wave_line_sparta',['--solver','sparta','--single-line','--lossless','--points','1']),
    ('wide_wave_p5p8',['--port-width','5.8','--points','3']),
    ('wide_feed_extension',['--single-line','--line-length','1.5','--points','3']),
]


def main():
    for case,options in CASES:
        points=options[options.index('--points')+1]
        solver=options[options.index('--solver')+1] if '--solver' in options else 'corvid'
        output=HERE/'results'/case/f'{solver}_{points}pt.npz'
        if output.exists():
            print('Already completed:',case,flush=True);continue
        print('Starting:',case,flush=True)
        with (HERE/f'{case}.log').open('w',encoding='utf-8') as fp:
            subprocess.run([sys.executable,'-m','half_wave.run',case,'--solve',*options],
                           stdout=fp,stderr=subprocess.STDOUT,check=True)
        print('Completed:',case,flush=True)


if __name__=='__main__':main()
