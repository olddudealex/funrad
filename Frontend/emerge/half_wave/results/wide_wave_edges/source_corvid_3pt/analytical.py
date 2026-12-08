"""Geometry-derived modal model; no independent tuning of modal impedances.

Run with the historical environment (contains the electrostatic dependencies):
  .\.venv\Scripts\python.exe -m half_wave.analytical
"""
import json
from pathlib import Path
import numpy as np
from simulation.coupled_2d import modes

HERE = Path(__file__).parent
C = 299792458.
F = np.linspace(5.725, 5.875, 101)*1e9


def response(f, length, mode):
    out = []
    for z, eps in ((mode['ze'],mode['ee']), (mode['zo'],mode['eo'])):
        theta = 2*np.pi*np.asarray(f)*length*1e-3*np.sqrt(eps)/C
        r = z/50
        den = 2*np.cos(theta)+1j*(r+1/r)*np.sin(theta)
        out.append((2/den,1j*(r-1/r)*np.sin(theta)/den))
    (te,ge),(to,go) = out
    return np.stack(((ge+go)/2,(te+to)/2,(ge-go)/2,(te-to)/2),axis=-1)


def db(s):
    return 20*np.log10(np.maximum(np.abs(s),1e-15))


def optimize(mode):
    half = C/(5.8e9*(np.sqrt(mode['ee'])+np.sqrt(mode['eo'])))*1000
    lengths = np.linspace(.95*half,1.05*half,2001)
    # This is a minimax length scan over the WHOLE band, not centre-null tuning.
    curves = db(response(F[:,None],lengths[None,:],mode))
    score = np.min(curves[...,3]-curves[...,2],axis=0)
    i = np.argmax(score)
    return dict(mean_half_mm=half, length_mm=float(lengths[i]), Dmin=float(score[i]))


def main():
    records = []
    cases = [(w,g,e,d) for w,g,e,d in
             [(.37,.25,4.8,10),(.37,.4,4.8,5),(.37,.6,4.8,5),(.37,.8,4.8,10),
              (.37,.6,4.7,10),(.37,.6,4.9,10),(.35,.6,4.8,10),(.39,.6,4.8,10),
              (.37,.58,4.8,10),(.37,.62,4.8,10),(.37,.6,4.8,10)]]
    for w,g,e,d in cases:
        ze,zo,ee,eo = modes(w*1000,g*1000,t_um=35,er=e,h_um=210.4,
                            d_um=d,lid_um=2500,xpad_um=1500)
        row = dict(width=w,gap=g,er=e,grid_um=d,ze=ze,zo=zo,ee=ee,eo=eo)
        row.update(optimize(row))
        records.append(row)
        print(json.dumps(row),flush=True)
    (HERE/'modal_screen_er4p8.json').write_text(json.dumps(records,indent=2)+'\n')


if __name__ == '__main__':
    main()
