"""Match the openEMS boxed experiment: PEC copper, conductive FR4.

Original 13.113036-mm outline; PEC walls y=+/-3.435 mm, lid z=2.5 mm;
1.85-mm WavePorts at the original end planes. No S-matrix clipping.
"""
import json,time,hashlib,shutil
from pathlib import Path
import numpy as np
import gmsh
import emerge as em
from .geometry import DEFAULT
from .comb_geometry import build
from .run import mesh,MESHES

HERE=Path(__file__).parent


def main():
    dest=HERE/'results/openems_box_PEC_conductive_FR4';dest.mkdir(parents=True,exist_ok=True)
    if (dest/'reference.npz').exists():
        print('Completed result already exists');return
    kappa=2*np.pi*5.8e9*8.8541878128e-12*4.8*.02
    pars=dict(DEFAULT,width=.37,gap=.13,length=5.1,feed=1.5,feed_spacing=2.5,
              side_margin=2.,port_width=1.85,conductivity=1e30,lossy=False,
              er=4.8,tand=0.,dielectric_conductivity=kappa)
    f=np.unique(np.r_[np.linspace(5.3,6.3,11),np.linspace(5.725,5.875,11)])
    em.set_threads(8)
    model,metal,ground,sub,ports,info=build(pars,'openems_box_reference')
    model.commit_geometry()
    from emerge._emerge.physics.microwave.bcs.port_bcs import ModalPort
    for old in list(model.mw.bc.oftype(ModalPort)):
        marker=old._signal_point;model.mw.bc.boundary_conditions.remove(old)
        new=model.mw.bc.WavePort(old.selection,old.port_number,number_of_modes=1)
        new._signal_point=marker
    model.mw.assembler.settings.mw_cap_sp_col=False
    model.mw.assembler.settings.mw_cap_sp_single=False
    model.mw.set_basis_space(element_order=2)
    model.mw.set_frequency_range(5.3e9,6.3e9,11)
    mesh(model,metal,sub,ports,MESHES['comb'])
    model.set_solver(em.solvers.Corvid).set_options(rtol=1e-9,maxiter=500)
    meta=dict(parameters_mm=pars,geometry=info,status='running',frequency_GHz=f.tolist(),
              tetrahedra=sum(len(t) for t in gmsh.model.mesh.getElements(3)[1]),
              boundary='PEC outer faces except WavePort apertures',
              source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    for name in ['openems_box_reference.py','comb_geometry.py','run.py']:
        shutil.copyfile(HERE/name,dest/name)
    (dest/'reference.json').write_text(json.dumps(meta,indent=2)+'\n')
    start=time.perf_counter()
    from emerge._emerge.physics.microwave.microwave_data import renormalise_s
    # One multi-frequency sweep reuses modal analysis / assembly / the
    # Corvid reference factorization. The frequency list need not be uniform.
    model.mw.frequencies=(f*1e9).tolist()
    data=model.mw.run_sweep(nthreads=8,frequency_groups=1)
    g=data.scalar.grid;s=np.asarray(g.Smat);z=np.asarray(g.Z0)
    s50=renormalise_s(s,z,50.)
    np.savez_compressed(dest/'reference.npz',f=np.asarray(g.freq).reshape(-1),Smat=s,Z0=z,Smat50=s50,beta=np.asarray(g.beta))
    meta.update(status='completed',solve_seconds=time.perf_counter()-start,
                max_reciprocity_error=float(abs(s50-s50.transpose(0,2,1)).max()),
                max_network_sigma=float(np.linalg.svd(s50,compute_uv=False)[:,0].max()))
    (dest/'reference.json').write_text(json.dumps(meta,indent=2)+'\n');print(meta,flush=True)


if __name__=='__main__':main()
