"""Read the S-parameter and noise tables of the QPL9504 datasheet into qpl9504.json (needs PyMuPDF: Simulation/.venv)."""
import json
from pathlib import Path
import pymupdf
HERE = Path(__file__).parent; doc = pymupdf.open(HERE.parents[2]/'Notes/Datasheets/LNA QPL9504.pdf')


def rows(page, n):
    t = [x.strip() for x in doc[page].get_text().split('\n')]; out = []; i = 0
    while i+n <= len(t):
        try: out.append([float(x) for x in t[i:i+n]]); i += n
        except ValueError: i += 1
    return out
s = [r for r in rows(2, 9) if 1 <= r[0] <= 6]; noise = [r for r in rows(3, 5) if 4 <= r[0] <= 6]
assert [r[0] for r in s] == [round(1+.1*i, 1) for i in range(51)] and [r[0] for r in noise] == [round(4+.1*i, 1) for i in range(21)]
(HERE/'qpl9504.json').write_text(json.dumps(dict(s=s, noise=noise)).replace('], [', '],\n [')+'\n'); print(len(s), len(noise))
