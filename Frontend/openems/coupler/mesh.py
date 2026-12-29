"""Cartesian grid in mm. Keep the 0.1 mm comb features visible to FDTD."""
import numpy as np


def uniform(start,stop,step):
    return np.linspace(start,stop,int(np.ceil((stop-start)/step))+1)


def outward(start,stop,first,max_step,ratio=1.35):
    """Explicit grading; avoid the abrupt joins SmoothMeshLines can leave."""
    sizes=[];size=first
    while size<max_step:
        sizes.append(size);size*=ratio
    remaining=stop-start-sum(sizes)
    if remaining<=0:raise ValueError('Insufficient extension for requested grading')
    count=int(np.ceil(remaining/max_step))
    sizes += [remaining/count]*count
    return np.r_[start,start+np.cumsum(sizes)]


FINE_LEFT=1.4
FINE_RIGHT=4.12


def distinct(values,tolerance=1e-9):
    """Merge roundoff duplicates at independently constructed grid joins."""
    a=np.sort(np.asarray(values))
    return a[np.r_[True,np.diff(a)>tolerance]]


def longitudinal_grid(length,step):
    """20 um through both combs/bends; up to 100 um along straight tracks.

    The left fine interval [1.4,4.12] encloses every nonhorizontal routed
    edge and every finger. Mirror it at the right end. Transverse sampling
    and the copper/substrate z grid are unchanged.
    """
    lead=FINE_LEFT-outward(0.,FINE_LEFT,step,.10)[::-1]
    fine=uniform(FINE_LEFT,FINE_RIGHT,step)
    middle=outward(FINE_RIGHT,length/2,step,.10)
    half=distinct(np.r_[lead,fine,middle])
    tail=outward(0.,6.,.10,.10)
    x=distinct(np.r_[-tail,half,length-half,length+tail])
    for anchor in [-6.,0.,length/2,length,length+6.]:
        x[np.abs(x-anchor)<1e-9]=anchor
    return x


def make_grid(length,h,copper,step=.02,profile='uniform'):
    # Mirror x and y so the grid cannot introduce a directional imbalance.
    # The core is fine throughout, including the 45-degree bends. Coarser
    # uniform port tails lead into PML. Z resolves both copper thickness
    # and substrate, without forcing micrometre-size cells in the air.
    core=uniform(0,length,step)
    tail=outward(0.,6.,step,.10)
    x=np.unique(np.r_[-tail,core,length+tail])
    if profile=='optimized':x=longitudinal_grid(length,step)
    elif profile!='uniform':raise ValueError(profile)
    centre=uniform(-1.6,1.6,step)
    positive=np.r_[centre[centre>=0],outward(1.6,8.,step,.4)[1:]]
    y=np.unique(np.r_[-positive,positive])
    z=np.r_[uniform(-h,0.,h/12),copper/2,outward(copper,8.,copper/2,.4)]
    for axis in [x,y,z]:
        d=np.diff(axis)
        assert np.min(d)>.001
        assert np.max(np.maximum(d[1:]/d[:-1],d[:-1]/d[1:]))<1.4
    return dict(x=x,y=y,z=z)


def describe(lines):
    shape=[len(lines[a])-1 for a in 'xyz']
    return dict(cells_xyz=shape,cells_total=int(np.prod(shape)),
        bounds_mm={a:[float(v[0]),float(v[-1])] for a,v in lines.items()},
        spacing_mm={a:dict(min=float(np.min(np.diff(v))),max=float(np.max(np.diff(v))),
                          largest_adjacent_ratio=float(np.max(np.maximum(np.diff(v)[1:]/np.diff(v)[:-1],np.diff(v)[:-1]/np.diff(v)[1:])))) for a,v in lines.items()})
