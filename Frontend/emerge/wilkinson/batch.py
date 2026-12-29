"""Run several cases, two at a time (each about 5 GB): python -m wilkinson.batch 'ring --name r1 --set top=2.4' ..."""
import os, subprocess, sys, shlex
from concurrent.futures import ThreadPoolExecutor

def one(line):
    out = subprocess.run([sys.executable, '-m', 'wilkinson.model', *shlex.split(line), '--threads', os.environ.get('THREADS', '8')], capture_output=True, text=True, encoding='utf-8', errors='replace')
    keep = [l for l in out.stdout.splitlines() if l.startswith('RESULT')]
    print('\n'.join(keep) or f'FAILED {line}\n'+out.stdout[-600:]+out.stderr[-900:], flush=True)

if __name__ == '__main__':
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', 2))) as pool:
        list(pool.map(one, sys.argv[1:]))
