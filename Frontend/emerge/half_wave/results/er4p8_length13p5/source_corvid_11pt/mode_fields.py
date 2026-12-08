"""Electrostatic illustration of this study's actual .37/.60 mm section."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from simulation.coupled_2d import field
from .plots import save


def main():
    fig,axes=plt.subplots(1,2,figsize=(12,4.5))
    for ax,odd,label in zip(axes,[False,True],['Even mode: +1 V / +1 V','Odd mode: +1 V / −1 V']):
        _,v,tags,eps,_=field(370,600,odd=odd,t_um=35,er=4.4,h_um=210.4,
                            d_um=5,lid_um=2500,xpad_um=1500)
        x=np.arange(v.shape[0])*.005
        x-=x[-1]/2
        z=np.arange(v.shape[1])*.005-.210
        im=ax.pcolormesh(x,z,v.T,cmap='RdBu_r',norm=TwoSlopeNorm(0,vmin=-1,vmax=1),shading='auto')
        ax.contour(x,z,v.T,levels=np.linspace(-.9,.9,19),colors='k',linewidths=.35,alpha=.4)
        ax.contour(x,z,tags.T,levels=[1.5],colors='#222222',linewidths=1)
        ax.axhline(0,color='#687987',ls='--',lw=1)
        ax.axhline(-.210,color='#344656',lw=3)
        ax.set(xlim=(-1.1,1.1),ylim=(-.23,.8),aspect='equal',title=label,xlabel='Across the two strips (mm)',ylabel='z (mm)')
        fig.colorbar(im,ax=ax,label='Potential (V)',fraction=.04)
    fig.suptitle('Same geometry, different dielectric filling → different propagation speeds')
    save(fig,'mode_fields')


if __name__=='__main__':main()
