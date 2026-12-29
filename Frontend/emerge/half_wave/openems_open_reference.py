"""Unshielded comb: same PEC / conductive FR4 as the existing openEMS run.

No metal lid or side walls. Radiation boundaries enclose an 8-mm air region;
FDTD uses PML, FEM uses absorbing radiation BCs. These are different numerical
approximations of the same open environment, stated explicitly in the report.
Also extract 50-ohm S from local E/H integrals, to test port readout separately
from the modal power projection. No measurements or geometry fitting involved.
"""
import json,time,hashlib,shutil,argparse
from pathlib import Path
import numpy as np
import gmsh
import emerge as em
from .geometry import DEFAULT
from .comb_geometry import build
from .run import mesh,MESHES

HERE=Path(__file__).parent
DEST=HERE/'results/unshielded_wave_target'
EPS0=8.8541878128e-12


def voltage_current(data,frequencies,length,h):
    """Midpoint quadrature, the same full-thickness contour as openEMS."""
    n=160;t=(np.arange(n)+.5)/n;zlo=-h/12;zhi=.035*1.5;half=.185+.02
    arrays=[]
    for f in frequencies:
        field=data.field.find(freq=float(f));V=np.zeros((4,4),complex);I=V.copy()
        for src in range(4):
            field.excite_port(src+1)
            for p,(x,y) in enumerate([(0.,1.25),(length,1.25),(0.,-1.25),(length,-1.25)]):
                # Sample a fraction of a micrometre inside the FEM domain.
                x=x+(1e-5 if x==0 else -1e-5)
                xx=np.full(n,x)*1e-3;yy=np.full(n,y)*1e-3
                e=field.interpolate(xx,yy,(-h+h*t)*1e-3)
                V[p,src]=-np.mean(e.Ez)*h*1e-3
                hb=field.interpolate(xx,(y-half+2*half*t)*1e-3,np.full(n,zlo)*1e-3)
                hr=field.interpolate(xx,np.full(n,y+half)*1e-3,(zlo+(zhi-zlo)*t)*1e-3)
                ht=field.interpolate(xx,(y+half-2*half*t)*1e-3,np.full(n,zhi)*1e-3)
                hl=field.interpolate(xx,np.full(n,y-half)*1e-3,(zhi-(zhi-zlo)*t)*1e-3)
                ix=((np.mean(hb.Hy)-np.mean(ht.Hy))*2*half+(np.mean(hr.Hz)-np.mean(hl.Hz))*(zhi-zlo))*1e-3
                I[p,src]=ix*(1 if p in [0,2] else -1)
        a=.5*(V+50*I);b=.5*(V-50*I)
        assert np.isfinite(a).all() and np.isfinite(b).all()
        s=np.linalg.solve(a.T,b.T).T
        arrays.append((s,V,I))
    return np.array([a[0] for a in arrays]),np.array([a[1] for a in arrays]),np.array([a[2] for a in arrays])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--half-wave',action='store_true')
    parser.add_argument('--solver',choices=['sparta','corvid'],default='corvid')
    parser.add_argument('--target-only',action='store_true',help='Three direct samples at the target-band edges and centre')
    parser.add_argument('--broad',action='store_true',help='Also solve the 1-GHz overview; requires a fresh --case')
    parser.add_argument('--abc-order',type=int,choices=[1,2],default=1)
    parser.add_argument('--case',help='Explicit fresh case directory')
    args=parser.parse_args()
    dest=HERE/'results/halfwave_unshielded_finiteCu' if args.half_wave else DEST
    if args.case:dest=HERE/'results'/args.case
    dest.mkdir(parents=True,exist_ok=True)
    if (dest/'reference.npz').exists():
        old=json.loads((dest/'reference.json').read_text())
        if old.get('abc_order')!=args.abc_order or (args.broad and len(old['frequency_GHz'])<11):
            raise RuntimeError('Completed case has different settings; choose a fresh --case')
        print('Using completed unshielded result',dest);return
    kappa=2*np.pi*5.8e9*EPS0*4.8*.02
    p=dict(DEFAULT,width=.37,gap=.13,length=5.1,feed=1.5,feed_spacing=2.5,
           side_margin=6.565,port_width=1.85,conductivity=1e30,lossy=False,
           er=4.8,tand=0.,dielectric_conductivity=kappa,air=8.,port_height=2.5)
    if args.half_wave:
        p.update(DEFAULT,air=8.,side_margin=4.815,port_width=5.0,
                 dielectric_conductivity=kappa,tand=0.,port_height=2.5,lossy=True)
    em.set_threads(8)
    builder=build
    if args.half_wave:
        from .geometry import build as builder
    model,metal,ground,sub,ports,info,air=builder(p,'unshielded_'+('halfwave' if args.half_wave else 'comb'),return_air=True)
    model.commit_geometry()
    from emerge._emerge.physics.microwave.bcs.port_bcs import ModalPort
    for old in list(model.mw.bc.oftype(ModalPort)):
        marker=old._signal_point;model.mw.bc.boundary_conditions.remove(old)
        new=model.mw.bc.WavePort(old.selection,old.port_number,number_of_modes=1)
        new._signal_point=marker
    from emerge._emerge.selection import FaceSelection
    excluded=metal.boundary()+ground.boundary()
    for port in ports:excluded=excluded+port.selection
    af=air.face('+z')+air.face('+y')+air.face('-y')+air.face('+x')+air.face('-x')
    af=af-excluded
    sf=(sub.face('+y')+sub.face('-y')+sub.face('+x')+sub.face('-x'))-excluded
    model.mw.bc.AbsorbingBoundary(af,order=args.abc_order)
    abc=model.mw.bc.AbsorbingBoundary(sf,order=1)
    # First-order outgoing-wave impedance on the dielectric's exposed edges.
    # omega=c0*k0; include precisely the same bulk conductivity as the volume.
    abc.get_gamma=lambda k0:1j*k0*np.sqrt(4.8-1j*kappa/(299792458*k0*EPS0))
    model.mw.assembler.settings.mw_cap_sp_col=False
    model.mw.assembler.settings.mw_cap_sp_single=False
    model.mw.set_basis_space(element_order=2)
    model.mw.set_frequency_range(5.3e9,6.3e9,11)
    mesh(model,metal,sub,ports,MESHES['wave_baseline' if args.half_wave else 'comb'])
    # Three direct target-band samples, plus the 1-GHz overview; no resonant fit.
    f=np.unique(np.round(np.r_[np.linspace(5.3,6.3,11),5.725,5.875],9))*1e9
    if args.half_wave or args.target_only or not args.broad:f=np.array([5.725,5.8,5.875])*1e9
    model.mw.frequencies=f.tolist()
    solver=model.set_solver(em.solvers.Corvid if args.solver=='corvid' else em.solvers.Sparta)
    if args.solver=='corvid':solver.set_options(rtol=1e-7,maxiter=300)
    meta=dict(parameters_mm=p,geometry=info,status='running',frequency_GHz=(f/1e9).tolist(),
              tetrahedra=sum(len(t) for t in gmsh.model.mesh.getElements(3)[1]),solver=args.solver,abc_order=args.abc_order,
              air_radiation_faces=af.tags,substrate_radiation_faces=sf.tags,
              boundary=f'No lid. Air order-{args.abc_order} ABC, exposed substrate first-order outgoing-wave BC. Copper / L2 use '+('finite-Cu surface impedance.' if args.half_wave else 'PEC.'),
              source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    for name in ['openems_open_reference.py','comb_geometry.py','geometry.py','run.py']:shutil.copyfile(HERE/name,dest/name)
    (dest/'reference.json').write_text(json.dumps(meta,indent=2)+'\n')
    start=time.perf_counter();data=model.mw.run_sweep(nthreads=8,frequency_groups=1)
    g=data.scalar.grid;s,z=np.asarray(g.Smat),np.asarray(g.Z0)
    from emerge._emerge.physics.microwave.microwave_data import renormalise_s
    s50=renormalise_s(s,z,50.)
    np.savez_compressed(dest/'reference.npz',f=np.asarray(g.freq).reshape(-1),Smat=s,Z0=z,Smat50=s50,beta=np.asarray(g.beta))
    meta.update(status='completed',solve_seconds=time.perf_counter()-start,
                max_reciprocity_error=float(abs(s50-s50.transpose(0,2,1)).max()),
                max_network_sigma=float(np.linalg.svd(s50,compute_uv=False)[:,0].max()))
    (dest/'reference.json').write_text(json.dumps(meta,indent=2)+'\n')
    # This diagnostic cannot invalidate / discard the completed modal result.
    try:
        if args.half_wave:
            print(meta,flush=True);return
        checkf=np.array([5.725,5.8,5.875])*1e9
        sv,V,I=voltage_current(data,checkf,info['total_length'],p['h'])
        np.savez_compressed(dest/'voltage_current.npz',f=checkf,Smat50=sv,V=V,I=I)
        print('VI_CHECK',20*np.log10(abs(sv[:,2,0]/sv[:,3,0])),flush=True)
    except Exception as error:
        (dest/'voltage_current_error.txt').write_text(repr(error))
    print(meta,flush=True)


if __name__=='__main__':main()
