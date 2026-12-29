"""Matched-metal straight-line FEM control for the openEMS probe check.

PEC, lossy FR4 (er=4.8,tand=.02), original 24.836518 mm guide length.
Uses the existing second-order WavePort/Corvid workflow, with no S clipping.
"""
import json,time,hashlib
from pathlib import Path
import numpy as np
import gmsh
import emerge as em
from .geometry import build,DEFAULT
from .run import mesh,MESHES


def main():
    dest=Path(__file__).parent/'results/openems_line_PEC_tand002'
    dest.mkdir(parents=True,exist_ok=True)
    output=dest/'reference.npz'
    if output.exists():print('Using completed reference',output);return
    pars=dict(DEFAULT,single_line=True,line_length=24.83651803615609,conductivity=1e30,lossy=False)
    em.set_threads(8)
    model,metal,ground,sub,ports,info=build(pars,'openems_line_reference')
    model.commit_geometry()
    from emerge._emerge.physics.microwave.bcs.port_bcs import ModalPort
    for old in list(model.mw.bc.oftype(ModalPort)):
        marker=old._signal_point;model.mw.bc.boundary_conditions.remove(old)
        new=model.mw.bc.WavePort(old.selection,old.port_number,number_of_modes=1);new._signal_point=marker
    model.mw.assembler.settings.mw_cap_sp_col=False;model.mw.assembler.settings.mw_cap_sp_single=False
    model.mw.set_basis_space(element_order=2);model.mw.set_frequency_range(5.725e9,5.875e9,11)
    mesh(model,metal,sub,ports,MESHES['wave_baseline'])
    model.mw.set_frequency_range(5.3e9,6.3e9,3)
    model.set_solver(em.solvers.Corvid).set_options(rtol=1e-9,maxiter=500)
    meta=dict(parameters_mm=pars,geometry=info,status='running',
              tetrahedra=sum(len(t) for t in gmsh.model.mesh.getElements(3)[1]),
              source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (dest/'reference.json').write_text(json.dumps(meta,indent=2)+'\n')
    started=time.perf_counter()
    data=model.mw.run_sweep(nthreads=8,frequency_groups=1)
    grid=data.scalar.grid;s,z=np.asarray(grid.Smat),np.asarray(grid.Z0)
    from emerge._emerge.physics.microwave.microwave_data import renormalise_s
    np.savez_compressed(output,f=np.asarray(grid.freq).reshape(-1),Smat=s,Z0=z,Smat50=renormalise_s(s,z,50.),beta=np.asarray(grid.beta))
    meta.update(status='completed',solve_seconds=time.perf_counter()-started)
    (dest/'reference.json').write_text(json.dumps(meta,indent=2)+'\n');print(meta)


if __name__=='__main__':main()
