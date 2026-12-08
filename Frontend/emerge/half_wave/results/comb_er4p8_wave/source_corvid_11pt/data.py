"""Saved-data summaries and portable four-port exports; no EM solve."""
import csv
import json
import numpy as np
from .plots import load,ASSETS
from .analytical import db


def metrics(case,points=11,solver='corvid'):
    f,s,meta=load(case,solver,points)
    a=db(s[:,:,0])
    result=dict(meta,case=case,points=points,solver=solver,frequency_GHz=f.tolist(),
                centre_db=a[np.argmin(abs(f-5.8))].tolist(),
                ranges_db=[[float(x.min()),float(x.max())] for x in a.T],
                power_by_port=np.sum(abs(s)**2,axis=1).tolist())
    if s.shape[1]==4:
        coupled,isolated=(2,3) if meta['parameters_mm'].get('geometry')=='original_comb' else (3,2)
        d=a[:,coupled]-a[:,isolated]
        result.update(Dmin=float(d.min()),Dmax=float(d.max()),coupled_port=coupled+1,isolated_port=isolated+1)
    return result


def touchstone(case,filename):
    f,s,meta=load(case)
    kind='Original comb' if meta['parameters_mm'].get('geometry')=='original_comb' else 'Half-wave'
    lines=[f'! {kind} FR-4 coupler. P1 input, P2 through, P3 near, P4 far.',
           '! Full four-port FEM result; all ports referenced to 50 ohms.',
           '# GHz S RI R 50']
    for freq,m in zip(f,s):
        for col in range(4):
            vals=' '.join(f'{v.real:.12e} {v.imag:.12e}' for v in m[:,col])
            lines.append((f'{freq:.9f} ' if col==0 else ' '*12)+vals)
    (ASSETS/filename).write_text('\n'.join(lines)+'\n')


def catalogue(rows):
    (ASSETS/'metrics.json').write_text(json.dumps(rows,indent=2)+'\n')
    flat=[]
    for r in rows:
        p=r['parameters_mm']
        flat.append(dict(case=r['case'],solver=r['solver'],points=r['points'],
                         length_mm=p['length'],er=p['er'],port_width_mm=p['port_width'],
                         feed_spacing_mm=p['feed_spacing'],feed_mm=p['feed'],
                         air_mm=p['air'],edge_mm=r['mesh']['edge'],
                         tetrahedra=r['tetrahedra'],Dmin_dB=r.get('Dmin',''),
                         S11_dB=r['centre_db'][0],S21_dB=r['centre_db'][1],
                         seconds=r['solve_seconds'],peak_RAM_GB=r['peak_RAM_GB']))
    with (ASSETS/'run_catalogue.csv').open('w',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=flat[0]);writer.writeheader();writer.writerows(flat)
