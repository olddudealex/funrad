"""Run several cases, WORKERS at a time: python -m detector_match.batch 'a1 --line 4.1 --stub 2.0' ..."""
import os, shlex, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

def one(line):
    o = subprocess.run([sys.executable, '-m', 'detector_match.model', *shlex.split(line)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    print('\n'.join(l[:400] for l in o.stdout.splitlines() if l.startswith('DONE')) or f'FAILED {line}\n'+o.stdout[-800:]+o.stderr[-1500:], flush=True)

if __name__ == '__main__':
    with ThreadPoolExecutor(int(os.environ.get('WORKERS', 2))) as pool: list(pool.map(one, sys.argv[1:]))
