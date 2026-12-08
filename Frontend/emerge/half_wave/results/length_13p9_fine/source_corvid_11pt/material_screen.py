"""Translate the existing straight-line phase estimates to a Dk hypothesis.

This is a fit of a uniform isotropic model, not an independent bulk-Dk test.
"""
import json
from .analytical import HERE,optimize
from simulation.coupled_2d import single,modes


def main():
    rows=[]
    for er in (4.4,4.6,4.8,5.0):
        z,eps=single(370,t_um=35,er=er,h_um=210.4,d_um=5,lid_um=4000,xpad_um=2500)
        rows.append(dict(er=er,Z0=z,eps_eff=eps))
        print(rows[-1],flush=True)
    ze,zo,ee,eo=modes(370,600,t_um=35,er=4.8,h_um=210.4,d_um=5,lid_um=2500,xpad_um=1500)
    mode=dict(ze=ze,zo=zo,ee=ee,eo=eo,er=4.8,gap=.6,width=.37,grid_um=5)
    mode.update(optimize(mode))
    data=dict(single_line=rows,coupled_er4p8=mode,measured_eps_eff_range=[3.34,3.45],
              measurement_reference='12_LINE_PARAMETERS_AND_MASK.md, phase-ratio estimates')
    (HERE/'material_screen.json').write_text(json.dumps(data,indent=2)+'\n')
    print(mode,flush=True)


if __name__=='__main__':main()
