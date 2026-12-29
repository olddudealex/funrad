"""Rebuild the original R058 copper outlines, without redesigning its fanouts.

Importing saved polygons avoids accidental changes while porting PCBNew's old
layer-index API to EMerge 3. Dimensions remain mm; the layout SHA is recorded.
"""
import hashlib
import json
from pathlib import Path
import numpy as np
import gmsh
import emerge as em
from simulation.geometry import install_polygon_dedupe

SOURCE=Path(__file__).resolve().parents[1]/'results_redesign'/'final51_copper9_e61849bc8c'/'layout.json'


def build(p,name,return_air=False):
    em.cleanup()
    install_polygon_dedupe()
    model=em.Simulation(name)
    mat=em.Material(er=p['er'],tand=p['tand'],cond=p.get('dielectric_conductivity',0.))
    copper=em.Material(cond=p['conductivity'],name='Copper' if p.get('lossy',True) else 'PEC')
    pcb=em.geo.PCBNew(p['h'],unit=1e-3,material=mat,layers=2,
          trace_material=copper,thick_traces=True,trace_thickness=p['copper']*1e-3)
    data=json.loads(SOURCE.read_text())
    polygons=data['polygons'];length=data['info']['total_x']
    for i,poly in enumerate(polygons):
        xy=np.asarray(poly)
        pcb.add_poly(xy[:,0].tolist(),xy[:,1].tolist(),layer=1,name=f'OriginalCopper{i}')
    metal=pcb.compile_paths(merge=True)
    half_width=p['feed_spacing']/2+p['width']/2+p['side_margin']
    pcb.set_bounds(0,-half_width,length,half_width)
    substrate=pcb.generate_pcb(True,merge=True)
    ground=em.geo.Box(length*1e-3,2*half_width*1e-3,p['copper']*1e-3,
              position=(0,-half_width*1e-3,(-p['h']-p['copper'])*1e-3),
              name='L2').set_material(copper).prio_set(pcb.conductor_priority)
    air=pcb.generate_air(p['air'])
    assert p['port_width']<p['feed_spacing']
    ports=[]
    for i,(x,y) in enumerate(((0,1.25),(length,1.25),(0,-1.25),(length,-1.25))):
        port=em.geo.Plate(np.array([x,y-p['port_width']/2,-p['h']])*1e-3,
               np.array([0,p['port_width'],0])*1e-3,
               np.array([0,0,p['h']+p.get('port_height',p['air'])])*1e-3,name=f'P{i+1}')
        port.properties+=em.WavePortAttribute(i+1,'TEM',False,1.85,np.array([x,y,0])*1e-3)
        ports.append(port)
    gmsh.model.occ.synchronize()
    info=dict(polygons=polygons,total_length=length,board_width=2*half_width,
              coupled_start=data['info']['x_start'],feed_spacing=2.5,feed=1.5,
              port_width=p['port_width'],geometry='original_comb',original_info=data['info'],
              outline_source=str(SOURCE.relative_to(SOURCE.parents[3])),
              outline_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
              box_z=[-p['h']-p['copper'],p['air']],
              air_bounds_mm=[[v*1000 for v in gmsh.model.getBoundingBox(*dt)] for dt in air.dimtags])
    result=(model,metal,ground,substrate,ports,info)
    return result+(air,) if return_air else result
