"""Line-pair, load and phase-test figures from saved extraction metrics.

The wave diagrams are drawn by coupler_deembed_diagram, in one shared style.

Run python -m reports.coupler_deembed_derivation. No new fits or FEM.
"""
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from .coupler_deembed import OUT, C0, HSRC, load, db
from coupon_10mm.report_line_parameters import smith_grid

BLUE, ORANGE, GREY = '#2369a1', '#b95d13', '#536570'


def block(ax, x, y, w, h, label, colour='#e9eef2'):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.03',fc=colour,ec=GREY))
    ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=11)


def arrow(ax, x0, x1, y, label, colour=BLUE):
    ax.annotate('',xy=(x1,y),xytext=(x0,y),arrowprops=dict(arrowstyle='->',lw=1.8,color=colour))
    ax.text((x0+x1)/2,y+.13,label,ha='center',va='bottom',fontsize=12,color=colour)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    artificial_phase_location()
    load_reflections()
    metrics=json.loads((OUT/'metrics.json').read_text())
    fig,axes=plt.subplots(1,2,figsize=(12,5.2),constrained_layout=True)
    f=np.linspace(5.3,6.3,501)
    for mm in [30,50,80]:
        delta=2*(2*np.pi*f*1e9*np.sqrt(3.43)/C0)*mm/1000
        axes[0].plot(f,2*abs(np.sin(delta/2)),label=f'Δlength = {mm} mm')
    axes[0].axvspan(5.725,5.875,alpha=.12,color=GREY)
    axes[0].set(xlabel='Frequency (GHz)',ylabel='Round-trip phase leverage (0…2)',ylim=(0,2.1),
                title='Line pairs: phase separation changes with frequency')
    axes[0].legend(fontsize=9);axes[0].grid(alpha=.25)
    labels=['All three lines','10 + 90 mm','10 + 40 mm','40 + 90 mm']
    horizontal=list(metrics['horizontal'].values())[:4]
    assert len(horizontal)==len(labels)
    for i,(label,row) in enumerate(zip(labels,horizontal)):
        d=row['directivity']['at_5p8GHz_dB']
        axes[1].plot(d,i,'o',color=BLUE)
        axes[1].text(d+.25,i,f'{d:.1f} dB',va='center',fontsize=9)
    axes[1].set_yticks(range(4),labels,fontsize=8)
    shared_rms=np.median([row['median_fit_rms'] for row in horizontal])
    axes[1].invert_yaxis();axes[1].set(xlim=(8,17),xlabel='Extracted horizontal D at 5.8 GHz (dB)',
        title=f'Four measured-line launch fits\nMedian data-fit RMS ≈ {shared_rms:.4f} (linear S units)')
    axes[1].title.set_fontsize(10)
    axes[1].grid(axis='x',alpha=.25)
    fig.savefig(OUT/'conditioning_and_variants.png',dpi=170);plt.close(fig)


def load_reflections():
    """Overlay indicated load S11; a was the LOAD calibration standard."""
    fig,ax=plt.subplots(figsize=(9,4.7),constrained_layout=True)
    smith,sa=plt.subplots(figsize=(6.8,6.1),constrained_layout=True)
    smith_grid(sa,zoom=True)
    sa.set(xlim=(-.16,.16),ylim=(-.16,.16))
    for name,color in zip('abc',[BLUE,ORANGE,'#238350']):
        f,s=load(HSRC/f'S11_load_{name}.s1p')
        y=db(s[:,0]);i=np.argmin(abs(f-5.8))
        label=f'Load {name}: {y[i]:.1f} dB at 5.8 GHz'
        if name=='a':label+=' (calibration LOAD)'
        ax.plot(f,y,lw=1,color=color,label=label)
        ax.plot(f[i],y[i],'o',ms=4,color=color)
        g=s[:,0]
        sa.plot(g.real,g.imag,lw=.7,alpha=.65,color=color,label=f'Load {name}')
        sa.plot(g[i].real,g[i].imag,'*',ms=13,color=color,
                markeredgecolor='black',markeredgewidth=.7,zorder=10)
    ax.axvspan(5.725,5.875,alpha=.12,color=GREY)
    ax.set(xlabel='Frequency (GHz)',ylabel='Indicated load S11 (dB)',xlim=(5.3,6.3),
           title='Measured a/b/c loads at their connector planes\nCalibration used load a; its absolute match is not independently known')
    ax.grid(alpha=.25);ax.legend(fontsize=9,loc='lower right')
    fig.savefig(OUT/'load_s11.png',dpi=180);plt.close(fig)
    sa.set_title('Load S11: zoomed 50 Ω Smith chart\nStars: 5.8 GHz; grid resistance normalised to 50 Ω',fontsize=12)
    sa.set(xlabel=r'Re($\Gamma$)',ylabel=r'Im($\Gamma$)')
    sa.legend(fontsize=10,loc='upper right')
    smith.savefig(OUT/'load_smith.png',dpi=180);plt.close(smith)


def artificial_phase_location():
    """The artificial rotation acts on a reflection, not a series phase shifter."""
    fig,ax=plt.subplots(figsize=(12,5.3))
    block(ax,2,2.1,3.7,1.5,'Fixture: launch + feed','#fff0de')
    block(ax,9,2.1,2.2,1.5,'Coupler core\nrefitted $\mathbf{S}_c$','#deebfa')
    ax.plot([.3,2],[2.85,2.85],color=GREY,lw=2)
    ax.plot([5.7,9],[2.85,2.85],color=GREY,lw=2)
    ax.text(.9,3.05,'SMA plane',ha='center',fontsize=10)
    ax.plot([5.7,5.7],[.6,4.6],ls=':',color=GREY,lw=1.2)
    ax.text(5.7,4.7,'Core-side fixture plane',ha='center',fontsize=10)
    arrow(ax,5.9,8.8,3.8,r'$h_f$ unchanged',BLUE)
    arrow(ax,8.8,5.9,1.9,r'$d_i$: incident from core',GREY)
    arrow(ax,5.9,8.8,.85,r'$f_{22}^{\prime}d_i$: reflected back to core','#bd3434')
    ax.annotate('',xy=(5.9,.85),xytext=(5.9,1.9),
                arrowprops=dict(arrowstyle='->',connectionstyle='arc3,rad=.8',color='#bd3434',lw=1.8))
    ax.text(3.2,1.25,r'$f_{22}^{\prime}=f_{22}e^{-j60^\circ}$',ha='center',fontsize=16,color='#bd3434',
            bbox=dict(boxstyle='round,pad=.35',fc='#fff3f3',ec='#bd3434'))
    ax.text(3.7,3.95,r'$f_{11}$ unchanged',ha='center',fontsize=12)
    ax.text(5.8,5.4,'Artificial −60° case: change the assumed core-side reflection on ALL FOUR fixtures',
            ha='center',fontsize=13)
    ax.text(5.8,.1,'One fixture shown. No series phase shifter is inserted; the same measured data are fitted again.',
            ha='center',fontsize=11)
    ax.set(xlim=(0,11.8),ylim=(-.2,5.85));ax.axis('off')
    fig.tight_layout();fig.savefig(OUT/'artificial_phase_location.png',dpi=180);plt.close(fig)


if __name__=='__main__':main()
