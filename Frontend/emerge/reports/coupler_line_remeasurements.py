"""Summarise the new line/load session without fitting old coupler data.

Run python -m reports.coupler_line_remeasurements. Explicit input names prevent
coupler files being added during the session from entering this calculation.
"""
import hashlib
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from coupon_10mm.report_revb_measurements import load,db
from coupon_10mm.report_line_parameters import derive,smith_grid
from .coupler_deembed import MEAS,OUT

SOURCE=MEAS/'2026-12-13-remeasurements'
ASSETS=OUT/'remeasurements_2026_12_13'
LINES=[('H10','H_Line10mm',10,'#0072b2'),('H40','H_Line40mm',40,'#d55e00'),
       ('H90','H_Line90mm',90,'#009e73'),('V90','V_Line90mm',90,'#aa4499')]


def main():
    ASSETS.mkdir(exist_ok=True,parents=True)
    series={};sources=[];summary={}
    fig,axes=plt.subplots(2,1,figsize=(10,7),sharex=True,constrained_layout=True)
    for key,stem,length,color in LINES:
        series[key]={}
        for direction,style in [('direct','-'),('reverse','--')]:
            sf=SOURCE/f'{stem}_{direction}.s2p';rf=SOURCE/f'{stem}_{direction}_termA.s1p'
            f,s=load(sf);ff,r=load(rf);assert np.array_equal(f,ff)
            assert s.shape==(1001,4) and r.shape==(1001,1)
            assert np.max(abs(s[:,2:]))==0,'Unexpected reverse columns: review loader'
            series[key][direction]=((f,s),(ff,r));sources += [sf,rf]
            axes[0].plot(f,db(s[:,1]),style,color=color,lw=1,label=f'{key[:1]} {length} mm' if direction=='direct' else None)
            axes[1].plot(f,db(r[:,0]),style,color=color,lw=1)
        i=np.argmin(abs(f-5.8));a=series[key]['direct'];b=series[key]['reverse']
        mask=(f>=5.725)&(f<=5.875)
        summary[key]=dict(S21_5p8_dB=[float(db(q[0][1][i,1])) for q in [a,b]],
            S11_termA_5p8_dB=[float(db(q[1][1][i,0])) for q in [a,b]],
            max_direction_S21_difference_target_dB=float(np.max(abs(db(a[0][1][mask,1])-db(b[0][1][mask,1])))))
    styles=[Line2D([0],[0],color='black',ls='-',label='Direct'),Line2D([0],[0],color='black',ls='--',label='Reverse')]
    handles,labels=axes[0].get_legend_handles_labels();axes[0].legend(handles=handles+styles,fontsize=8,ncol=3)
    for ax,ylabel,title in zip(axes,['S21 (dB)','S11 with external A (dB)'],
            ['New transmission measurements','New reflection measurements: receiver replaced by load A']):
        ax.set(ylabel=ylabel,title=title,xlim=(5.3,6.3));ax.grid(alpha=.25);ax.axvspan(5.725,5.875,color='gray',alpha=.1)
    axes[1].set_xlabel('Frequency (GHz)');fig.savefig(ASSETS/'lines.png',dpi=180);plt.close(fig)

    fig,axes=plt.subplots(2,2,figsize=(11,7),sharex=True,constrained_layout=True)
    for ax,(key,stem,length,color) in zip(axes.flat,LINES):
        for direction,style in [('direct','-'),('reverse','--')]:
            measured,terminated=series[key][direction]
            ax.plot(f,db(measured[1][:,0]),style,color='#666666',lw=.8,label=f'VNA receiver, {direction}')
            ax.plot(f,db(terminated[1][:,0]),style,color=color,lw=1,label=f'External A, {direction}')
        ax.set(title=f'{key[:1]} {length} mm',xlabel='Frequency (GHz)',ylabel='S11 (dB)',xlim=(5.3,6.3))
        ax.grid(alpha=.25);ax.legend(fontsize=7);ax.axvspan(5.725,5.875,color='gray',alpha=.1)
    fig.suptitle('Same line: receiver attached versus external load A')
    fig.savefig(ASSETS/'receiver_vs_loadA.png',dpi=180);plt.close(fig)

    fig,axes=plt.subplots(1,2,figsize=(12,4.7),constrained_layout=True)
    extracts={}
    for length,color,turns in [(40,'#d55e00',1),(90,'#009e73',3)]:
        extracts[str(length)]={}
        for direction,style in [('direct','-'),('reverse','--')]:
            extra=derive(series[f'H{length}'][direction][0],series['H10'][direction][0],(length-10)/1000,turns)
            label=f'New {length}/10 mm, {direction}'
            axes[0].plot(f,extra['eps'],style,color=color,lw=1,label=label)
            axes[1].plot(f,extra['attenuation']*10,style,color=color,lw=1,label=label)
            extracts[str(length)][direction]=dict(eps_eff_5p8=float(extra['eps'][i]),
                 attenuation_dB_per_cm_5p8=float(extra['attenuation'][i]*10),turns=turns)
        oldshort=load(MEAS/'coupon_revB_7628_horizontal_10mm_5.3_6.3GHz_nanoVNA.s2p')
        oldlong=load(MEAS/f'coupon_revB_7628_horizontal_{length}mm_5.3_6.3GHz_nanoVNA.s2p')
        old=derive(oldlong,oldshort,(length-10)/1000,turns)
        for ax,y in zip(axes,[old['eps'],old['attenuation']*10]):
            ax.plot(oldshort[0],y,':',lw=1,color=color,alpha=.4,label=f'November {length}/10 mm')
        sources += [MEAS/'coupon_revB_7628_horizontal_10mm_5.3_6.3GHz_nanoVNA.s2p',
                    MEAS/f'coupon_revB_7628_horizontal_{length}mm_5.3_6.3GHz_nanoVNA.s2p']
    for ax,title,ylabel in zip(axes,['Phase-derived effective permittivity','Differential line attenuation'],
                               ['Effective permittivity','Attenuation (dB/cm)']):
        ax.set(xlabel='Frequency (GHz)',ylabel=ylabel,title=title,xlim=(5.3,6.3));ax.grid(alpha=.25)
        ax.legend(fontsize=7);ax.axvspan(5.725,5.875,color='gray',alpha=.1)
    fig.savefig(ASSETS/'propagation.png',dpi=180);plt.close(fig)

    fig,axes=plt.subplots(1,2,figsize=(11,4.8),constrained_layout=True)
    smith_grid(axes[1],zoom=True);axes[1].set(xlim=(-.13,.13),ylim=(-.13,.13))
    loads={}
    for name,color in [('A','#0072b2'),('B','#d55e00')]:
        path=SOURCE/f'S11-load-{name}.s1p';lf,s=load(path);sources.append(path);g=s[:,0]
        li=np.argmin(abs(lf-5.8));loads[name]=dict(indicated_S11_5p8_dB=float(db(g[li])))
        axes[0].plot(lf,db(g),color=color,lw=1,label=f'New load {name}')
        axes[1].plot(g.real,g.imag,color=color,lw=.7,alpha=.7,label=f'New load {name}')
        axes[1].plot(g[li].real,g[li].imag,'*',color=color,ms=12,markeredgecolor='black',markeredgewidth=.6)
    axes[0].set(xlabel='Frequency (GHz)',ylabel='Indicated S11 (dB)',xlim=(5.3,6.3),title='New A/B load measurements')
    axes[0].grid(alpha=.25);axes[0].legend(fontsize=9)
    axes[1].set_title('Zoomed 50 Ω Smith chart; stars: 5.8 GHz');axes[1].legend(fontsize=9)
    fig.savefig(ASSETS/'loads.png',dpi=180);plt.close(fig)
    result=dict(session=SOURCE.name,lines=summary,propagation=extracts,loads=loads,
                calibration_LOAD_standard='User used part of load A for main calibration because of male/female connectors; exact subassembly and adapter planes not yet specified',
                load_measurement_LOAD_standard='Complete load A assembly used as LOAD calibration standard; complete A and complete B then measured',
                source_sha256={str(file.relative_to(MEAS)):hashlib.sha256(file.read_bytes()).hexdigest() for file in set(sources)})
    (ASSETS/'metrics.json').write_text(json.dumps(result,indent=2)+'\n')
    # Figures and numbers only: the notes are written by hand.
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
