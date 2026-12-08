"""One reproducible FEM case. EMerge 3.0.10, second-order fields, CPU double.

Run from Frontend/emerge, using .venv-emerge3/Scripts/python.exe:
  -m half_wave.run initial --mesh
  -m half_wave.run initial --solve --solver corvid --points 11
Every case retains its geometry, mesh rules, raw complex S/Z0 and provenance.
"""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import sys
import time
import numpy as np
import gmsh
import emerge as em
import psutil
from .geometry import build, DEFAULT

sys.stdout.reconfigure(encoding='utf-8',errors='replace')
sys.stderr.reconfigure(encoding='utf-8',errors='replace')
HERE = Path(__file__).parent
RESULTS = HERE/'results'
MESHES = {'baseline':dict(trace=.20,edge=.07,port=.16,substrate=.65,resolution=.15),
          'comb':dict(trace=.15,edge=.04,port=.32,substrate=.65,resolution=.12),
          'comb_refined':dict(trace=.12,edge=.03,port=.32,substrate=.65,resolution=.12),
          'wave_baseline':dict(trace=.20,edge=.07,port=.32,substrate=.65,resolution=.15),
          'wave_refined':dict(trace=.16,edge=.05,port=.32,substrate=.65,resolution=.15),
          'wave_port_refined':dict(trace=.20,edge=.07,port=.28,substrate=.65,resolution=.15),
          'edge_refined':dict(trace=.16,edge=.045,port=.16,substrate=.65,resolution=.15),
          'fine':dict(trace=.15,edge=.045,port=.11,substrate=.45,resolution=.12)}


def write(path, obj):
    path.write_text(json.dumps(obj,indent=2,default=lambda x:float(x))+'\n',encoding='utf-8')


def mesh(model, metal, substrate, ports, rules):
    model.mw.set_resolution(rules['resolution'])
    model.mesher.set_domain_size(substrate,rules['substrate']*1e-3)
    model.mesher.set_boundary_size(metal,rules['trace']*1e-3,growth_rate=1.4)
    model.mesher.set_trace_refinement(metal.face('-z'),qualtity_factor=2,
          min_size=rules['edge']*1e-3,edge_size=rules['edge']*1e-3,growth_rate=1.5)
    for port in ports:
        model.mesher.set_face_size(port,rules['port']*1e-3)
    model.generate_mesh()


def pictures(dest, model, metal, ground, substrate, ports, info):
    """Render actual meshed CAD surfaces, without an interactive window."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import pyvista as pv
    from coupon_10mm.view import surface_mesh
    fig,ax=plt.subplots(figsize=(13,4))
    for poly in info['polygons']:
        a=np.array(poly);ax.fill(a[:,0],a[:,1],color='#c57c37',ec='#694422')
    x=info['total_length']
    yfeed=info['feed_spacing']/2
    comb=info.get('geometry')=='original_comb'
    for label,px,py in [('P1 input',0,yfeed),('P2 through',x,yfeed),
                         ('P3 coupled' if comb else 'P3 isolated',0,-yfeed),
                         ('P4 isolated' if comb else 'P4 coupled',x,-yfeed)]:
        ax.annotate(label,(px,py),xytext=(px,py+(.7 if py>0 else -.9)),
                    ha='left' if px==0 else 'right',fontsize=11)
    ax.set(xlabel='x (mm)',ylabel='y (mm)',aspect='equal',ylim=(-yfeed-1.6,yfeed+1.6),
           title=('Original comb coupler' if comb else 'Uncompensated half-wave coupler')+' — actual copper outline')
    ax.grid(alpha=.2);fig.tight_layout();fig.savefig(dest/'layout.png',dpi=180);plt.close(fig)
    tags,xyz,_=gmsh.model.mesh.getNodes()
    xyz=np.array(xyz).reshape(-1,3)*1000
    index={int(t):i for i,t in enumerate(tags)}
    signal=surface_mesh(metal.boundary().tags,xyz,index)
    gnd=surface_mesh(ground.boundary().tags,xyz,index)
    dielectric=surface_mesh(substrate.boundary().tags,xyz,index)
    for kind in ('geometry','mesh','mesh_detail'):
        p=pv.Plotter(off_screen=True,window_size=(1600,850))
        p.set_background('#f5f7fb')
        p.add_mesh(gnd,color='#59768b',opacity=.25)
        p.add_mesh(dielectric,color='#4da67c',opacity=.10)
        p.add_mesh(signal,color='#cd843d',show_edges=kind!='geometry',edge_color='#694422',line_width=.5)
        if kind!='mesh_detail':
            for port in ports:
                p.add_mesh(surface_mesh(port.tags,xyz,index),color='#8050a0',opacity=.3)
            p.camera_position=[(x/2-9,-22,19),(x/2,0,0),(0,0,1)]
            p.enable_parallel_projection();p.camera.parallel_scale=x*.33
        else:
            p.camera_position=[(info['coupled_start'],0,15),(info['coupled_start'],0,0),(0,1,0)]
            p.enable_parallel_projection();p.camera.parallel_scale=1.3
        p.add_text({'geometry':'3-D FEM geometry: copper / FR-4 / L2 / modal planes',
                    'mesh':'Actual FEM surface mesh',
                    'mesh_detail':'Actual edge mesh at the fanout / coupled-line junction'}[kind],
                    font_size=16,color='#253a48',position='upper_left')
        p.add_axes();p.screenshot(str(dest/f'{kind}.png'));p.close()


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('case')
    ap.add_argument('--length',type=float,default=DEFAULT['length'])
    ap.add_argument('--gap',type=float,default=DEFAULT['gap'])
    ap.add_argument('--er',type=float,default=DEFAULT['er'])
    ap.add_argument('--air',type=float,default=DEFAULT['air'])
    ap.add_argument('--port-width',type=float,default=DEFAULT['port_width'])
    ap.add_argument('--feed-spacing',type=float,default=DEFAULT['feed_spacing'])
    ap.add_argument('--feed',type=float,default=DEFAULT['feed'])
    ap.add_argument('--side-margin',type=float,default=DEFAULT['side_margin'])
    ap.add_argument('--mesh-level',choices=MESHES,default='wave_baseline')
    ap.add_argument('--solver',choices=['corvid','sparta'],default='corvid')
    ap.add_argument('--points',type=int,default=11)
    ap.add_argument('--mesh',action='store_true')
    ap.add_argument('--solve',action='store_true')
    ap.add_argument('--images',action='store_true')
    ap.add_argument('--lossless',action='store_true',help='Diagnostic only: PEC copper and zero dielectric loss')
    ap.add_argument('--uncapped',action='store_true',default=True,help='Retain uncorrected S (now the default for all new runs)')
    ap.add_argument('--single-line',action='store_true',help='Uniform two-port line control using the same port dimensions')
    ap.add_argument('--line-length',type=float,help='Length of a uniform-line control, mm')
    ap.add_argument('--original-comb',action='store_true',help='Import exact original R058 copper outlines')
    ap.add_argument('--port-kind',choices=['modal','wave'],default='wave',
                    help='WavePort uses the new rank-one modal termination and power projection')
    args=ap.parse_args()
    if args.original_comb and '--mesh-level' not in sys.argv:
        args.mesh_level='comb'
    assert not (args.original_comb and args.single_line), 'Choose one geometry'
    dest=RESULTS/args.case;dest.mkdir(parents=True,exist_ok=True)
    pars=dict(DEFAULT,length=args.length,gap=args.gap,er=args.er,air=args.air,
              port_width=args.port_width,feed_spacing=args.feed_spacing,feed=args.feed,
              side_margin=args.side_margin)
    if args.original_comb:
        pars.update(geometry='original_comb',width=.37,gap=.13,length=5.1,
                    feed=1.5,feed_spacing=2.5,side_margin=2.,
                    port_width=args.port_width if '--port-width' in sys.argv else 1.85)
    if args.lossless:pars.update(lossy=False,tand=0.,conductivity=1e30)
    if args.single_line:pars['single_line']=True
    if args.line_length is not None:
        assert args.single_line and args.line_length>0
        pars['line_length']=args.line_length
    if args.port_kind=='wave':pars['port_kind']='wave'
    rules=MESHES[args.mesh_level]
    fingerprint=hashlib.sha256(json.dumps([pars,rules],sort_keys=True).encode()).hexdigest()
    config=dict(parameters_mm=pars,mesh=rules,fingerprint=fingerprint,
                versions={n:importlib.metadata.version(n) for n in ('emerge','sparta-solver','corvid-solver','gmsh','numpy','scipy')},
                python=platform.python_version(),threads=8,element_order=2,
                frequency_GHz=np.linspace(5.725,5.875,args.points).tolist() if args.points>1 else [5.8],
                solver=args.solver,rtol=1e-9,reference_ohms=50,uncapped=args.uncapped,
                port_kind=args.port_kind)
    if (dest/'config.json').exists():
        old=json.loads((dest/'config.json').read_text())
        assert old['fingerprint']==fingerprint,'Case name already has different geometry/mesh'
    write(dest/'config.json',config)
    source=dest/f'source_{args.solver}_{args.points}pt';source.mkdir(exist_ok=True)
    for path in HERE.glob('*.py'):
        (source/path.name).write_bytes(path.read_bytes())
    em.set_threads(8)
    start=time.perf_counter()
    if args.original_comb:
        from .comb_geometry import build as build_comb
        model,metal,ground,substrate,ports,info=build_comb(pars,'comb_'+args.case)
    else:
        model,metal,ground,substrate,ports,info=build(pars,'half_wave_'+args.case)
    write(dest/'geometry.json',info)
    model.commit_geometry()
    if args.port_kind=='wave':
        # PCB.modal_port auto-installs legacy ModalPort. Replace each whole BC,
        # preserving its positive conductor marker and physical port number.
        from emerge._emerge.physics.microwave.bcs.port_bcs import ModalPort
        for old in list(model.mw.bc.oftype(ModalPort)):
            signal_point=old._signal_point
            model.mw.bc.boundary_conditions.remove(old)
            new=model.mw.bc.WavePort(old.selection,old.port_number,number_of_modes=1)
            new._signal_point=signal_point
    if args.uncapped:
        model.mw.assembler.settings.mw_cap_sp_col=False
        model.mw.assembler.settings.mw_cap_sp_single=False
    model.mw.set_basis_space(element_order=2)
    frequencies=np.asarray(config['frequency_GHz'])*1e9
    # Hold the meshing wavelength fixed even for a single-frequency solver check.
    model.mw.set_frequency_range(5.725e9,5.875e9,11)
    # Regenerating is deterministic; keeps mesh comparisons independent of caches.
    mesh(model,metal,substrate,ports,rules)
    config.update(nodes=len(gmsh.model.mesh.getNodes()[0]),
        tetrahedra=sum(len(t) for t in gmsh.model.mesh.getElements(3)[1]),
        geometry_mesh_seconds=time.perf_counter()-start)
    write(dest/'config.json',config)
    gmsh.write(str(dest/'mesh.msh'))
    if args.images or args.mesh:
        pictures(dest,model,metal,ground,substrate,ports,info)
    if not args.solve:
        print('Mesh/geometry complete; no EM solve',flush=True);return
    model.mw.set_frequency_range(float(frequencies[0]),float(frequencies[-1]),len(frequencies))
    output=dest/f'{args.solver}_{args.points}pt.npz'
    assert not output.exists(),f'Completed result exists: {output}'
    # PCB.modal_port attaches WavePortAttribute; commit_geometry installs the BCs.
    solver=model.set_solver(em.solvers.Corvid if args.solver=='corvid' else em.solvers.Sparta)
    if args.solver=='corvid':solver.set_options(rtol=1e-9,maxiter=500)
    started=time.perf_counter()
    config.update(status='running');write(dest/f'{args.solver}_{args.points}pt.json',config)
    try:
        data=model.mw.run_sweep(nthreads=8,frequency_groups=1)
        grid=data.scalar.grid
        f=np.asarray(grid.freq).reshape(-1)
        s,z=np.asarray(grid.Smat),np.asarray(grid.Z0)
        from emerge._emerge.physics.microwave.microwave_data import renormalise_s
        s50=renormalise_s(s,z,50.)
        assert s50.shape==(args.points,len(ports),len(ports)) and np.all(np.isfinite(s50))
        assert np.all((z.real>35)&(z.real<65)),z
        np.savez(output,f=f,Smat=s,Z0=z,Smat50=s50,beta=np.asarray(grid.beta))
        config.update(status='completed',solve_seconds=time.perf_counter()-started,
                      peak_RAM_GB=psutil.Process().memory_info().peak_wset/1e9,
                      reciprocity_max=float(np.max(abs(s50-s50.transpose(0,2,1)))),
                      max_singular_value=float(np.max(np.linalg.svd(s50,compute_uv=False))))
        assert config['reciprocity_max']<5e-4,'Reciprocity check failed'
        if not args.uncapped:
            assert config['max_singular_value']<1.005,'Passivity check failed'
        if args.solver=='corvid' and solver._sol is not None:
            config['last_solver_info']=solver._sol.info
        # A compact, reproducible FEM field image: horizontal plane halfway
        # through the substrate, P1 excited, all other ports matched.
        field=data.field.find(freq=float(f[np.argmin(abs(f-5.8e9))]))
        field.excite_port(1)
        half_window=max(1.7,pars['feed_spacing']/2+.5) if not args.single_line else 1.7
        xx,yy=np.meshgrid(np.linspace(.05,info['total_length']-.05,350),
                          np.linspace(-half_window,half_window,160))
        eh=field.interpolate(xx*1e-3,yy*1e-3,np.full_like(xx,-pars['h']*.5e-3))
        np.savez_compressed(dest/f'{args.solver}_{args.points}pt_fields.npz',
                            x=xx,y=yy,Ex=eh.Ex,Ey=eh.Ey,Ez=eh.Ez,f=field.freq,z_mm=-pars['h']/2)
        print('COMPLETED',json.dumps(config,default=str),flush=True)
    except Exception as error:
        config.update(status='failed',error=repr(error),solve_seconds=time.perf_counter()-started)
        raise
    finally:
        write(dest/f'{args.solver}_{args.points}pt.json',config)


if __name__=='__main__':main()
