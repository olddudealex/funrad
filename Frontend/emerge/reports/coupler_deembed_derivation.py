"""Teaching figures from explicit wave paths and saved extraction metrics.

Run python -m reports.coupler_deembed_derivation. No new fits or FEM.
"""
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from .coupler_deembed import OUT, C0

BLUE, ORANGE, GREY = '#2369a1', '#b95d13', '#536570'


def block(ax, x, y, w, h, label, colour='#e9eef2'):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.03',fc=colour,ec=GREY))
    ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=11)


def arrow(ax, x0, x1, y, label, colour=BLUE):
    ax.annotate('',xy=(x1,y),xytext=(x0,y),arrowprops=dict(arrowstyle='->',lw=1.8,color=colour))
    ax.text((x0+x1)/2,y+.13,label,ha='center',va='bottom',fontsize=12,color=colour)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    fig,ax=plt.subplots(figsize=(11,4.7))
    block(ax,1,1.5,1.5,2,'Launch A\nconnector → track','#fff0de')
    block(ax,7.5,1.5,1.5,2,'Launch B\ntrack → connector','#fff0de')
    ax.plot([2.5,7.5],[2.5,2.5],color=GREY,lw=5)
    ax.text(5,2.65,r'$x=e^{-\gamma\ell}$ per pass',ha='center',fontsize=12)
    for x,label in [(1,'VNA plane'),(2.5,'pad centre'),(7.5,'pad centre'),(9,'VNA plane')]:
        ax.plot([x,x],[.95,4.0],ls=':',color=GREY,lw=1)
        ax.text(x,4.1,label,ha='center',fontsize=9)
    arrow(ax,0,1,2.5,r'$a_1$'); arrow(ax,9,10,2.5,r'$b_2$')
    arrow(ax,2.6,7.4,3.55,'')
    ax.text(2.7,3.7,r'$u$',ha='left',color=BLUE,fontsize=12)
    ax.text(7.3,3.7,r'$xu$',ha='right',color=BLUE,fontsize=12)
    arrow(ax,7.4,2.6,1.25,'',ORANGE)
    ax.text(2.7,1.4,r'$e_{11}x^2u$',ha='left',color=ORANGE,fontsize=12)
    ax.text(7.3,1.4,r'$e_{11}xu$',ha='right',color=ORANGE,fontsize=12)
    ax.text(5,.45,r'At A: returning wave reflects again → $q u=e_{11}^{2}x^{2}u$',ha='center',fontsize=12)
    ax.text(9.7,1.55,r'$a_2=0$',ha='center',fontsize=11)
    ax.set(xlim=(-.2,10.4),ylim=(0,4.8)); ax.axis('off')
    ax.set_title('One internal round trip: two propagations and two reflections',fontsize=14)
    fig.tight_layout(); fig.savefig(OUT/'wave_paths.png',dpi=170);plt.close(fig)

    fig,axes=plt.subplots(1,2,figsize=(12,5),gridspec_kw={'width_ratios':[1.15,1]})
    ax=axes[0];block(ax,2,1.5,2,4,'Four-port\ncore\n$\mathbf{S}_c$','#deebfa')
    for i,y in enumerate([4.9,3.9,2.9,1.9]):
        block(ax,-.3,y-.27,1.1,.55,f'Fixture {i+1}','#fff0de')
        ax.plot([-1,-.3],[y,y],color=GREY);ax.plot([.8,2],[y,y],color=GREY)
    ax.text(-.9,5.75,'connector\nplanes',ha='center',fontsize=10)
    ax.text(1.4,5.75,'core\nplanes',ha='center',fontsize=10)
    ax.text(1.1,1.0,'Each fixture connects to one port only:\nfixture matrices are diagonal.',ha='center',fontsize=11)
    ax.set(xlim=(-1.5,4.5),ylim=(.3,6.6));ax.axis('off')
    ax=axes[1];block(ax,1.5,2,2,1,'One fixture\n(port i)','#fff0de');block(ax,5.2,2,1.8,1,'Core','#deebfa')
    arrow(ax,0,1.4,3.6,r'$a_i$');arrow(ax,1.4,0,1.4,r'$b_i$',ORANGE)
    arrow(ax,3.6,5.1,3.6,r'$c_i$');arrow(ax,5.1,3.6,1.4,r'$d_i$',ORANGE)
    ax.text(3.4,.4,r'$b_i=f_{11,i}a_i+h_i d_i$'+'\n'+r'$c_i=h_i a_i+f_{22,i}d_i$',ha='center',fontsize=13)
    ax.set(xlim=(-.4,7.3),ylim=(0,5));ax.axis('off')
    fig.suptitle('Same fixture equations at all four ports; vectors collect the four waves',fontsize=14)
    fig.tight_layout();fig.savefig(OUT/'four_port_waves.png',dpi=170);plt.close(fig)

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
    labels=['All three lines','10 + 90 mm','10 + 40 mm','40 + 90 mm',
            'No launch reflections','Reflections ×1.5','Reflection phase +60°','Reflection phase −60°']
    horizontal=list(metrics['horizontal'].values())
    assert len(horizontal)==len(labels)
    for i,(label,row) in enumerate(zip(labels,horizontal)):
        d=row['directivity']['at_5p8GHz_dB'];rms=row['median_fit_rms']
        axes[1].plot(d,i,'o',color=BLUE if i<4 else ORANGE)
        axes[1].text(d+.25,i,f'{d:.1f} dB; RMS {rms:.4f}',va='center',fontsize=8)
    axes[1].set_yticks(range(8),labels,fontsize=8)
    axes[1].invert_yaxis();axes[1].set(xlim=(7,32),xlabel='Extracted D at 5.8 GHz (dB)',
        title='Same coupler data, eight fixture assumptions')
    axes[1].grid(axis='x',alpha=.25)
    fig.savefig(OUT/'conditioning_and_variants.png',dpi=170);plt.close(fig)


if __name__=='__main__':main()
