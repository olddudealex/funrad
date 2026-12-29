"""Geometry only. Dimensions in mm; SI conversion belongs to PCBNew.

Two equal-width traces, one 45-degree fanout at each end, continuous L2.
Physical numbering: P1 upper left, P2 upper right, P3 lower left, P4 lower right.
"""
import emerge as em
import gmsh
from simulation.geometry import level_change, outline

DEFAULT = dict(width=.37, gap=.60, length=13.5, feed=3.,
               feed_spacing=6., h=.2104, copper=.035, er=4.8, tand=.02,
               conductivity=5.8e7, air=2.5, side_margin=3., port_width=5.)


def build(p, name, return_air=False):
    assert p['port_width'] < p['feed_spacing'], 'Modal faces must not overlap'
    assert p['port_width']/2 < p['side_margin']+p['width']/2, 'Port must fit on the box end face'
    em.cleanup()
    model = em.Simulation(name)
    dielectric = em.Material(er=p['er'], tand=p['tand'], cond=p.get('dielectric_conductivity',0.))
    copper = em.Material(cond=p['conductivity'], name='Copper' if p.get('lossy',True) else 'PEC')
    pcb = em.geo.PCBNew(p['h'], unit=1e-3, material=dielectric, layers=2,
                       trace_material=copper, thick_traces=True,
                       trace_thickness=p['copper']*1e-3)
    rise = (p['feed_spacing']-p['width']-p['gap'])/2
    dx, diagonal = level_change(p['width'], rise, 45.)
    assert diagonal > .05
    total_length=2*(p['feed']+dx)+p['length']
    if p.get('single_line') and p.get('line_length') is not None:
        total_length=p['line_length']
    names = ('P1', 'P2', 'P3', 'P4')
    routes=((1,'P1','P2'), (-1,'P3','P4')) if not p.get('single_line') else ()
    if p.get('single_line'):
        names=('P1','P2')
        pcb.new(0,0,p['width'],(1,0),trace_layer=1).store('P1').straight(total_length).store('P2')
    for sign, start, end in routes:
        path = pcb.new(0, sign*p['feed_spacing']/2, p['width'], (1,0), trace_layer=1)
        path.store(start).straight(p['feed'])
        path.turn(sign*45, corner_type='square', dsratio=.5)
        path.straight(diagonal).turn(-sign*45, corner_type='square', dsratio=.5)
        path.straight(p['length'])
        path.turn(-sign*45, corner_type='square', dsratio=.5)
        path.straight(diagonal).turn(sign*45, corner_type='square', dsratio=.5)
        path.straight(p['feed']).store(end)
    polygons = [outline(path) for path in pcb.paths]
    ports = [pcb.modal_port(pcb.load(n), i+1, height=p.get('port_height',p['air']), width=p['port_width'],
                           mode_type='TEM', target_neff=1.8) for i,n in enumerate(names)]
    metal = pcb.compile_paths(merge=True)
    pcb.determine_bounds(leftmargin=0, rightmargin=0,
                         topmargin=p['side_margin'], bottommargin=p['side_margin'])
    substrate = pcb.generate_pcb(True, merge=True)
    # PCB 3 uses integer layer indices; build L2 explicitly so its TOP is -h.
    ground = em.geo.Box(pcb.width*1e-3,pcb.length*1e-3,p['copper']*1e-3,
              position=(pcb.origin[0]*1e-3,pcb.origin[1]*1e-3,(-p['h']-p['copper'])*1e-3),
              name='L2').set_material(copper).prio_set(pcb.conductor_priority)
    air=pcb.generate_air(p['air'])
    gmsh.model.occ.synchronize()
    info = dict(polygons=polygons, coupled_start=p['feed']+dx,
                total_length=total_length,
                board_width=pcb.length,
                feed_spacing=p['feed_spacing'],feed=p['feed'],port_width=p['port_width'],
                box_z=[-p['h']-p['copper'], p['air']],
                air_bounds_mm=[[v*1000 for v in gmsh.model.getBoundingBox(*dt)] for dt in air.dimtags])
    result=(model,metal,ground,substrate,ports,info)
    return result+(air,) if return_air else result
