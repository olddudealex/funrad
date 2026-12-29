"""Match openEMS geometry, feed tails and core voltage/current observations.

Small 50-ohm lumped sources are 3 mm OUTSIDE the core. Their imperfect
termination is removed by S=B inv(A), observing all V/I waves at the core.
Only PEC copper/L2 remain conducting boundaries; all other exterior faces
are outgoing-wave boundaries. No modal aperture and no metal lid are added.
"""
import argparse,json,time,hashlib,shutil
from pathlib import Path
import numpy as np
import gmsh
import emerge as em
from simulation.geometry import install_polygon_dedupe
from .run import mesh,MESHES

HERE=Path(__file__).parent
EPS0=8.8541878128e-12
H=.2104;T=.035;ER=4.8
KAPPA=2*np.pi*5.8e9*EPS0*ER*.02


def integrate(data,f,definitions):
    n=160;t=(np.arange(n)+.5)/n;zlo=-H/12;zhi=1.5*T;half=.205
    allS=[];allV=[];allI=[]
    for freq in f:
        field=data.field.find(freq=float(freq));count=len(definitions)
        V=np.zeros((count,count),complex);I=V.copy()
        for src in range(count):
            field.excite_port(src+1)
            for p,(x,y,sign) in enumerate(definitions):
                xx=np.full(n,x)*1e-3;yy=np.full(n,y)*1e-3
                e=field.interpolate(xx,yy,(-H+H*t)*1e-3)
                V[p,src]=-np.mean(e.Ez)*H*1e-3
                hb=field.interpolate(xx,(y-half+2*half*t)*1e-3,np.full(n,zlo)*1e-3)
                hr=field.interpolate(xx,np.full(n,y+half)*1e-3,(zlo+(zhi-zlo)*t)*1e-3)
                ht=field.interpolate(xx,(y+half-2*half*t)*1e-3,np.full(n,zhi)*1e-3)
                hl=field.interpolate(xx,np.full(n,y-half)*1e-3,(zhi-(zhi-zlo)*t)*1e-3)
                I[p,src]=sign*((np.mean(hb.Hy)-np.mean(ht.Hy))*2*half+(np.mean(hr.Hz)-np.mean(hl.Hz))*(zhi-zlo))*1e-3
        a=.5*(V+50*I);b=.5*(V-50*I)
        assert np.isfinite(a).all() and np.isfinite(b).all()
        allS.append(np.linalg.solve(a.T,b.T).T);allV.append(V);allI.append(I)
    return np.array(allS),np.array(allV),np.array(allI)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--geometry',choices=['line','comb','halfwave'],default='comb')
    ap.add_argument('--broad',action='store_true')
    ap.add_argument('--solver',choices=['corvid','sparta'],default='corvid')
    args=ap.parse_args();dest=HERE/'results'/('unshielded_vi_'+args.geometry)
    dest.mkdir(parents=True,exist_ok=True)
    if (dest/'reference.npz').exists():print('Using completed result',dest);return
    if args.geometry=='line':
        L=24.83651803615609;ys=[0.];polys=[[[0,-.185],[L,-.185],[L,.185],[0,.185]]]
    else:
        source=(HERE.parents[0]/'results_redesign/final51_copper9_e61849bc8c/layout.json' if args.geometry=='comb'
                else HERE/'results/wide_wave_p5p0/geometry.json')
        data=json.loads(source.read_text());polys=data['polygons']
        L=data['info']['total_x'] if args.geometry=='comb' else data['total_length']
        ys=[1.25,-1.25] if args.geometry=='comb' else [3.,-3.]
    definitions=[(0,y,1) if side==0 else (L,y,-1) for y in ys for side in [0,1]]
    # Port order: P1 upper left, P2 upper right, P3 lower left, P4 lower right.
    em.cleanup();install_polygon_dedupe();em.set_threads(8)
    model=em.Simulation('openems_matched_'+args.geometry)
    diel=em.Material(er=ER,cond=KAPPA);copper=em.Material(cond=1e30,name='PEC')
    pcb=em.geo.PCBNew(H,unit=1e-3,material=diel,layers=2,trace_material=copper,
                        thick_traces=True,trace_thickness=T*1e-3)
    for j,poly in enumerate(polys):
        xy=np.array(poly);pcb.add_poly(xy[:,0].tolist(),xy[:,1].tolist(),layer=1,name=f'Core{j}')
    for y in ys:
        for xa,xb in [(-6.,0.),(L,L+6.)]:
            pcb.add_poly([xa,xb,xb,xa],[y-.185,y-.185,y+.185,y+.185],layer=1,name='UniformTail')
    metal=pcb.compile_paths(merge=True);pcb.set_bounds(-6.,-8.,L+6.,8.)
    sub=pcb.generate_pcb(True,merge=True)
    ground=em.geo.Box((L+12)*1e-3,.016,T*1e-3,position=(-.006,-.008,(-H-T)*1e-3),name='L2').set_material(copper).prio_set(pcb.conductor_priority)
    air=pcb.generate_air(8.)
    ports=[]
    for p,(x,y,sign) in enumerate(definitions):
        sx=-3. if sign>0 else L+3.
        ports.append(em.geo.Plate(np.array([sx,y-.185,-H])*1e-3,
            np.array([0,.37,0])*1e-3,np.array([0,0,H])*1e-3,name=f'ExternalSource{p+1}'))
    model.commit_geometry()
    for p,port in enumerate(ports):model.mw.bc.LumpedPort(port,p+1,width=.37e-3,height=H*1e-3,direction=(0,0,1),Z0=50)
    excluded=metal.boundary()+ground.boundary()
    af=(air.face('+z')+air.face('+y')+air.face('-y')+air.face('+x')+air.face('-x'))-excluded
    sf=(sub.face('+y')+sub.face('-y')+sub.face('+x')+sub.face('-x'))-excluded
    model.mw.bc.AbsorbingBoundary(af,order=1)
    abc=model.mw.bc.AbsorbingBoundary(sf,order=1)
    abc.get_gamma=lambda k0:1j*k0*np.sqrt(ER-1j*KAPPA/(299792458*k0*EPS0))
    model.mw.assembler.settings.mw_cap_sp_col=False;model.mw.assembler.settings.mw_cap_sp_single=False
    model.mw.set_basis_space(element_order=2);model.mw.set_frequency_range(5.3e9,6.3e9,11)
    rules=dict(MESHES['comb' if args.geometry=='comb' else 'wave_baseline'],port=.10)
    mesh(model,metal,sub,ports,rules)
    f=np.array([5.725,5.8,5.875])
    if args.broad:f=np.unique(np.round(np.r_[f,np.linspace(5.3,6.3,11)],9))
    model.mw.frequencies=(f*1e9).tolist()
    solver=model.set_solver(em.solvers.Corvid if args.solver=='corvid' else em.solvers.Sparta)
    if args.solver=='corvid':solver.set_options(rtol=1e-7,maxiter=300)
    else:solver.config(verbose=True)
    meta=dict(status='running',geometry=args.geometry,definitions_mm=definitions,
        parameters=dict(er=ER,dielectric_conductivity=KAPPA,copper='PEC',h_mm=H,t_mm=T),
        core_length_mm=L,uniform_tails_mm=6.,source_offset_mm=3.,air_height_mm=8.,board_halfwidth_mm=8.,
        boundary='No lid. First-order outgoing-wave boundaries on all exposed air/substrate edges; only copper and L2 are PEC.',
        readout='Local V/I at original core planes, S=B inv(A), reference 50 ohms; feed-plane lumped S is not used',
        mesh=rules,tetrahedra=sum(len(t) for t in gmsh.model.mesh.getElements(3)[1]),solver=args.solver,
        frequency_GHz=f.tolist())
    for file in [Path(__file__),HERE/'run.py']:
        shutil.copyfile(file,dest/file.name)
    meta['source_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (dest/'reference.json').write_text(json.dumps(meta,indent=2)+'\n')
    start=time.perf_counter();data=model.mw.run_sweep(nthreads=8,frequency_groups=1)
    g=data.scalar.grid;freq=np.asarray(g.freq).reshape(-1)
    s,V,I=integrate(data,freq,definitions)
    np.savez_compressed(dest/'reference.npz',f=freq,Smat50=s,V=V,I=I,feed_Smat=np.asarray(g.Smat))
    meta.update(status='completed',solve_seconds=time.perf_counter()-start,
                max_reciprocity_error=float(abs(s-s.transpose(0,2,1)).max()),
                max_network_sigma=float(np.linalg.svd(s,compute_uv=False)[:,0].max()))
    (dest/'reference.json').write_text(json.dumps(meta,indent=2)+'\n')
    print('COMPLETED',json.dumps(meta),flush=True)
    print('S1_dB',20*np.log10(abs(s[:,:,0])),flush=True)


if __name__=='__main__':main()
