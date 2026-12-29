"""Build original R058 copper in openEMS and open AppCSXCAD. No implicit solve.

From Frontend/openems:
    .\.venv\Scripts\python.exe -m coupler.model --preview
    .\.venv\Scripts\python.exe -m coupler.model --build-only
The FDTD run requires the separate explicit --run option.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import importlib.metadata
import time

# These wheels need NumPy 1.x and the installed openEMS DLLs. Isolated venv
# avoids changing either of the existing EMerge environments.
INSTALL=Path(os.environ.get('OPENEMS_INSTALL_PATH',r'C:\Fun\openEMS'))
os.environ['OPENEMS_INSTALL_PATH']=str(INSTALL)
DLL_HANDLE=os.add_dll_directory(str(INSTALL)) if os.name=='nt' else None
from CSXCAD import ContinuousStructure
from openEMS import openEMS
import numpy as np
from .mesh import make_grid,describe

HERE=Path(__file__).resolve().parent
OUTLINE=HERE/'copper_outline.json'
H=.2104
COPPER=.035
ER=4.8
TAND=.020
F0=5.8e9


LINE_LENGTH=24.83651803615609  # Same length as saved EMerge straight-line control.


def build(step=.02,excited=1,max_steps=300000,mesh_profile='uniform',pulse_bandwidth_ghz=1.,geometry='comb',environment='open'):
    outline=json.loads(OUTLINE.read_text())
    length=outline['info']['total_x'] if geometry=='comb' else LINE_LENGTH
    fdtd=openEMS(NrTS=max_steps,EndCriteria=1e-5)
    fdtd.SetGaussExcite(F0,pulse_bandwidth_ghz*1e9)
    boundaries=({'boxed':['PML_8','PML_8','PEC','PEC','PEC','PEC'],
                 'mur':['PML_8','PML_8','MUR','MUR','PEC','MUR'],
                 'open':['PML_8','PML_8','PML_8','PML_8','PEC','PML_8']})[environment]
    fdtd.SetBoundaryCond(boundaries)
    csx=ContinuousStructure();fdtd.SetCSX(csx)
    grid=csx.GetGrid();grid.SetDeltaUnit(1e-3)
    lines=make_grid(length,H,COPPER,step,profile=mesh_profile)
    if environment=='boxed':
        from .mesh import uniform,outward,distinct
        half_width=3.435;lid=2.5;port_width=1.85
        half=np.r_[uniform(0.,1.6,step),outward(1.6,half_width,step,.30)[1:]]
        # Snap nearby lines before inserting the exact PEC guide walls.
        for wall in [.325,2.175]:
            half=half[abs(half-wall)>.009]
            half=np.r_[half,wall]
        lines['y']=distinct(np.r_[-half,half])
        lines['z']=np.r_[uniform(-H,0.,H/12),COPPER/2,outward(COPPER,lid,COPPER/2,.30)]
    if geometry=='line':
        # A uniform guide only needs fine TRANSVERSE sampling. Longitudinal
        # cells stay at 0.1 mm, with exact planes at x=0 and x=LINE_LENGTH.
        from .mesh import uniform,outward,distinct
        lines['x']=distinct(np.r_[uniform(-6.,0.,.1),uniform(0.,length,.1),uniform(length,length+6.,.1)])
        half=np.r_[uniform(0.,.30,step),outward(.30,8.,step,.4)[1:]]
        lines['y']=distinct(np.r_[-half,half])
    for axis,values in lines.items():grid.AddLine(axis,values)
    # Constant conductivity gives exactly tan(delta)=.020 at 5.8 GHz.
    # Its small frequency variation is recorded, not silently called a
    # frequency-independent loss tangent.
    kappa=2*np.pi*F0*8.8541878128e-12*ER*TAND
    substrate=csx.AddMaterial('FR4_er4p8',epsilon=ER,kappa=kappa)
    substrate.SetColor('#70ac83',alpha=80)
    substrate.AddBox([lines['x'][0],lines['y'][0],-H],[lines['x'][-1],lines['y'][-1],0],priority=0)
    metal=csx.AddMetal('Top_copper_PEC_35um')
    metal.SetColor('#d18c32',alpha=255)
    polygons=outline['polygons'] if geometry=='comb' else [[[0.,-.185],[length,-.185],[length,.185],[0.,.185]]]
    for poly in polygons:
        metal.AddLinPoly(np.asarray(poly).T,norm_dir='z',elevation=0,length=COPPER,priority=10)
    ground=csx.AddMetal('L2_ground')
    ground.SetColor('#7895a5',alpha=80)
    ground.AddBox([lines['x'][0],lines['y'][0],-H],[lines['x'][-1],lines['y'][-1],-H],priority=10)
    if environment=='boxed':
        # The FEM end face is PEC except for two 1.85-mm modal apertures.
        # Continue each aperture as its own PEC-walled uniform guide to PML.
        # Thus a matched guide replaces the FEM WavePort, with the same core
        # box, port cross-section and reference plane (x=0 or x=length).
        walls=csx.AddMetal('PEC_port_guide_walls')
        for xa,xb in [(lines['x'][0],0.),(length,lines['x'][-1])]:
            for ya,yb in [(-half_width,-2.175),(-.325,.325),(2.175,half_width)]:
                walls.AddBox([xa,ya,-H],[xb,yb,lid],priority=20)
    ports=[]
    portinfo=[]
    # Uniform tails outside the old FEM end planes feed/absorb the modes.
    # Voltage/current measurement planes remain x=0 and x=original length.
    definitions=[(1,'left',1.25),(2,'right',1.25),(3,'left',-1.25),(4,'right',-1.25)] if geometry=='comb' else [(1,'left',0.),(2,'right',0.)]
    for nr,side,y in definitions:
        left=side=='left'
        outer=float(lines['x'][0] if left else lines['x'][-1])
        original=0 if left else length
        inner=.8 if left else length-.8
        metal.AddBox([min(outer,original),y-.185,0],[max(outer,original),y+.185,COPPER],priority=10)
        port=fdtd.AddMSLPort(nr,metal,[outer,y-.185,0],[inner,y+.185,-H],
            'x','z',excite=1 if nr==excited else 0,FeedShift=3.,MeasPlaneShift=6.,priority=10)
        ports.append(port)
        # Keep the original readout as a diagnostic in the SAME FDTD run.
        # The native zero-height contour assumes a sheet conductor; here the
        # top metal occupies 0...35 um and must be fully enclosed by H.
        for name in port.I_filenames:
            primitive=csx.GetPropertiesByName(name)[0].GetAllPrimitives()[0]
            original_start=np.array(primitive.GetStart());original_stop=np.array(primitive.GetStop())
            legacy=csx.AddProbe('legacy_'+name,p_type=1,weight=port.direction,norm_dir=0)
            legacy.AddBox(original_start,original_stop)
            fixed_start=original_start.copy();fixed_stop=original_stop.copy()
            fixed_start[1]=y-.185-step;fixed_stop[1]=y+.185+step
            fixed_start[2]=-H/12;fixed_stop[2]=COPPER+COPPER/2
            primitive.SetStart(fixed_start);primitive.SetStop(fixed_stop)
        portinfo.append(dict(number=nr,side=side,y_mm=y,reference_x_mm=original,
                             native_measurement_x_mm=float(port.measplane_pos)))
    meta=dict(geometry='original compensated comb coupler, no SMA launches' if geometry=='comb' else 'straight microstrip control, no SMA launches',
        geometry_kind=geometry,
        source=outline['source'],source_sha256=outline['source_sha256'],
        outline_sha256=hashlib.sha256(OUTLINE.read_bytes()).hexdigest(),
        original_length_mm=length,uniform_coupled_length_mm=5.1 if geometry=='comb' else None,width_mm=.37,gap_mm=.13 if geometry=='comb' else None,
        copper_thickness_mm=COPPER,copper_model='finite-thickness PEC for first independent check',
        substrate_h_mm=H,er=ER,tand_at_5p8=TAND,dielectric_conductivity_S_per_m=kappa,
        no_soldermask=True,grid=describe(lines),requested_core_step_mm=step,
        current_probe_full_thickness=True,current_probe_z_mm=[-H/12,COPPER*1.5],legacy_current_probes_saved=True,
        mesh_profile=mesh_profile,
        fine_x_intervals_mm=([[1.4,4.12],[length-4.12,length-1.4]] if mesh_profile=='optimized' else [[0.,length]]) if geometry=='comb' else [],
        excitation_center_GHz=F0/1e9,excitation_bandwidth_parameter_GHz=pulse_bandwidth_ghz,
        boundaries=boundaries,environment=environment,ports=portinfo,
        matched_box_mm=([0.,length,-half_width,half_width,-H,lid] if environment=='boxed' else None),
        matched_port_width_mm=(port_width if environment=='boxed' else None),
        port_type='native openEMS MSL voltage/current port',excited_port=excited,
        added_straight_tail_per_side_mm=6.,
        frequency_GHz=[5.3,6.3],native_versions={n:importlib.metadata.version(n) for n in ['openEMS','CSXCAD','numpy']},
        status='geometry prepared; FDTD status is recorded separately in each result directory')
    return fdtd,csx,ports,meta


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument('--preview',action='store_true',help='Open native AppCSXCAD; does not run FDTD')
    mode.add_argument('--build-only',action='store_true')
    mode.add_argument('--run',action='store_true',help='Explicitly run FDTD after preview approval')
    ap.add_argument('--step',type=float,default=.02,help='Core x/y mesh step, mm')
    ap.add_argument('--geometry',choices=['comb','line'],default='comb')
    ap.add_argument('--environment',choices=['open','boxed','mur'],default='open',help='open=PML; mur=first-order radiation; boxed=PEC lid/sides and modal apertures')
    ap.add_argument('--mesh-profile',choices=['uniform','optimized'],default='uniform')
    ap.add_argument('--pulse-bandwidth-ghz',type=float,default=1.,help='Gaussian fc parameter; analysis frequencies remain 5.3-6.3 GHz')
    ap.add_argument('--excite-port',type=int,choices=range(1,5),default=1)
    ap.add_argument('--threads',type=int,default=8)
    ap.add_argument('--max-steps',type=int,default=300000)
    ap.add_argument('--case',default='baseline',help='Name of a fresh result directory')
    ap.add_argument('--postprocess',action='store_true',help='Generate comparison plots automatically after P1 completes')
    args=ap.parse_args()
    cpu_placement=None
    if args.run and args.environment=='mur' and os.name=='nt':
        from .cpu import pin
        cpu_placement=pin(threads=args.threads)
    if args.postprocess and args.excite_port!=1:ap.error('--postprocess currently supports P1 only')
    if args.pulse_bandwidth_ghz<=0:ap.error('Pulse bandwidth must be positive')
    fdtd,csx,ports,meta=build(args.step,args.excite_port,args.max_steps,args.mesh_profile,args.pulse_bandwidth_ghz,args.geometry,args.environment)
    meta['cpu_placement']=cpu_placement
    target=HERE/'build';target.mkdir(parents=True,exist_ok=True)
    xml=target/('comb_coupler.xml' if args.geometry=='comb' else 'straight_line.xml')
    csx.Write2XML(str(xml))
    # AppCSXCAD uses the geometry/grid XML. This 0.0.36 Python binding writes
    # the FDTD configuration itself only when Run is explicitly requested.
    (target/'model.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(json.dumps(meta,indent=2),flush=True)
    if args.run:
        dest=HERE/'results'/args.case/f'p{args.excite_port}_step{args.step:g}'
        dest.mkdir(parents=True,exist_ok=True)
        if any(dest.iterdir()):raise RuntimeError('Results already exist; choose a fresh --case')
        meta.update(status='running',threads=args.threads,max_steps=args.max_steps,pid=os.getpid(),
                    started_at_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()))
        source=dest/'source';source.mkdir()
        source_files=[HERE/n for n in ['model.py','mesh.py','postprocess.py','port_diagnostics.py','copper_outline.json','cpu.py']]
        for path in source_files:(source/path.name).write_bytes(path.read_bytes())
        meta['source_sha256_files']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in source_files}
        (dest/'model.json').write_text(json.dumps(meta,indent=2)+'\n')
        started=time.perf_counter()
        try:
            fdtd.Run(str(dest),cleanup=False,numThreads=args.threads,verbose=1)
            f=np.linspace(5.3e9,6.3e9,1001)
            for port in ports:port.CalcPort(str(dest),f,ref_impedance=50)
            np.savez_compressed(dest/'waves.npz',f=f,
                incident=np.array([p.uf_inc for p in ports]),reflected=np.array([p.uf_ref for p in ports]))
            native_z=[];legacy_z=[]
            for port in ports:
                port.ReadUIData(str(dest),f);native_z.append(port.Z_ref)
                names=port.I_filenames.copy();port.I_filenames=['legacy_'+n for n in names]
                port.ReadUIData(str(dest),f);legacy_z.append(port.Z_ref);port.I_filenames=names
            np.savez_compressed(dest/'impedance_probes.npz',f=f,Z_closed=np.array(native_z),Z_legacy=np.array(legacy_z))
            meta.update(status='completed',run_seconds=time.perf_counter()-started)
        except Exception as error:
            meta.update(status='failed',error=repr(error),run_seconds=time.perf_counter()-started)
            raise
        finally:(dest/'model.json').write_text(json.dumps(meta,indent=2)+'\n')
        if args.postprocess:
            subprocess.run([os.sys.executable,'-m','coupler.postprocess','--case',args.case,'--step',str(args.step)],
                           cwd=HERE.parent,check=True)
    elif not args.build_only:
        viewer=INSTALL/'AppCSXCAD.exe'
        if not viewer.exists():raise FileNotFoundError(viewer)
        p=subprocess.Popen([str(viewer),str(xml)],cwd=INSTALL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,close_fds=True)
        print(f'Native AppCSXCAD opened (PID {p.pid}); solver NOT started.')


if __name__=='__main__':main()
