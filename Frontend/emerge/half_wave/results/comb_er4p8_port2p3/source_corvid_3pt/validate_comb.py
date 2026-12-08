"""Original comb rerun: fixed R058 outline, updated dielectric and WavePorts."""
import subprocess
import sys
from .validate import HERE

CASES=[
    ('comb_er4p8_wave',['--points','11','--images']),
    ('comb_er4p4_wave',['--er','4.4','--points','3']),
    ('comb_er4p8_port2p3',['--port-width','2.3','--points','3']),
    ('comb_er4p8_refined',['--mesh-level','comb_refined','--points','3']),
    ('comb_er4p8_pec',['--lossless','--points','1']),
]


def main():
    for case,options in CASES:
        n=options[options.index('--points')+1]
        if (HERE/'results'/case/f'corvid_{n}pt.npz').exists():
            print('Already completed:',case,flush=True);continue
        print('Starting:',case,flush=True)
        with (HERE/f'{case}.log').open('w',encoding='utf-8') as fp:
            subprocess.run([sys.executable,'-m','half_wave.run',case,'--original-comb','--solve',
                            '--mesh-level','comb','--port-kind','wave',*options],
                           stdout=fp,stderr=subprocess.STDOUT,check=True)
        print('Completed:',case,flush=True)


if __name__=='__main__':main()
