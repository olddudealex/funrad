"""Plot measured-line fits separately from artificial launch assumptions.

python -m reports.coupler_deembed_ranges regenerates figures from the saved
complex samples, without fitting or FEM. The main extraction refreshes samples.
"""
import json
import numpy as np
import matplotlib.pyplot as plt
from .coupler_deembed import OUT, VARIANTS, db, axis, save
from .coupler_solver_comparison import add_matched

SAMPLE=OUT/'fixture_variants.npz'


def save_samples(f,results,vertical,f44,s44,fem_f,fem_s,raw_ac):
    arrays=dict(f=f,f44=f44,s44=s44,fem_f=fem_f,fem_s=fem_s,raw_ac=raw_ac,
                names=np.array(list(results)),vertical_names=np.array(list(vertical)))
    for prefix,group in [('h',results),('v',vertical)]:
        for i,row in enumerate(group.values()):
            for key in ['S11','S21','S31','S41']:
                arrays[f'{prefix}{i}_{key}']=row[key]
    np.savez_compressed(SAMPLE,**arrays)


def main():
    data=np.load(SAMPLE);f=data['f'];keys=['S11','S21','S31','S41']
    names=data['names'].tolist()
    assert names==[v[0] for v in VARIANTS]
    h=[{k:data[f'h{i}_{k}'] for k in keys} for i in range(8)]
    fem_f,fem_s=data['fem_f'],data['fem_s']
    f44,s44=data['f44'],data['s44']
    fig,axes=plt.subplots(2,2,figsize=(11,7.4),constrained_layout=True)
    for ax,key,col in zip(axes.flat,keys,range(4)):
        y=np.array([db(row[key]) for row in h[:4]])
        ax.fill_between(f,y.min(0),y.max(0),color='#0072b2',alpha=.18,
                        label='Range: 4 measured-line launch fits')
        ax.plot(f,y[0],color='#0072b2',lw=1.1,label='Nominal: 10+40+90 mm')
        ax.plot(f44,db(s44[:,col,0]),'o:',color='#333333',ms=3,lw=1,label='EMerge, εr 4.4 (design)')
        ax.plot(fem_f,db(fem_s[:,col,0]),'s:',color='#d55e00',ms=3,lw=1,label='EMerge, εr 4.8, finite Cu')
        add_matched(ax,col=col)
        axis(ax,f'{key} (dB)',f'Horizontal core, {key}: measured-line fits only')
    axes[0,1].set_ylim(-2,1);save(fig,'deembedded_core_measured_lines.png')
    fig,ax=plt.subplots(figsize=(10,5),constrained_layout=True)
    d=np.array([db(row['S31'])-db(row['S41']) for row in h[:4]])
    ax.fill_between(f,d.min(0),d.max(0),color='#0072b2',alpha=.18,
                    label='Horizontal range: 4 measured-line fits')
    ax.plot(f,d[0],color='#0072b2',label='Horizontal nominal')
    # Old vertical coupler load letters were incorrect; exclude those curves.
    ax.plot(f,data['raw_ac'],color='#999999',lw=.8,label='Horizontal raw apparent D (a/c)')
    ax.plot(f44,db(s44[:,2,0])-db(s44[:,3,0]),'o:',color='#333333',ms=3,label='EMerge, εr 4.4')
    ax.plot(fem_f,db(fem_s[:,2,0])-db(fem_s[:,3,0]),'s:',color='#d55e00',ms=3,label='EMerge, εr 4.8, finite Cu')
    add_matched(ax)
    ax.set_ylim(0,40);axis(ax,'Directivity S31 − S41 (dB)','Main comparison: measured-line launch fits only')
    save(fig,'directivity_measured_lines.png')

    # Separate explicit curves: no envelope mixing artificial and fitted cases.
    fig,axes=plt.subplots(2,2,figsize=(11,7.4),constrained_layout=True)
    labels=['Assume zero launch reflections','Assume reflection amplitudes ×1.5',
            'Assume core-side phase +60°','Assume core-side phase −60°']
    colors=['#d55e00','#8c68ad','#a67c00','#009e73']
    for ax,key in zip(axes.flat,keys):
        ax.plot(f,db(h[0][key]),color='#333333',ls='--',label='Nominal measured-line fit')
        for row,label,color in zip(h[4:],labels,colors):
            ax.plot(f,db(row[key]),lw=.9,color=color,label=label)
        axis(ax,f'{key} (dB)',f'Artificial launch sensitivity: {key}')
    save(fig,'artificial_core.png')
    fig,ax=plt.subplots(figsize=(10,5),constrained_layout=True)
    ax.plot(f,d[0],color='#333333',ls='--',label='Nominal measured-line fit')
    for row,label,color in zip(h[4:],labels,colors):
        ax.plot(f,db(row['S31'])-db(row['S41']),lw=1,color=color,label=label)
    ax.set_ylim(0,40);axis(ax,'Directivity S31 − S41 (dB)','Artificial assumptions only: same coupler recordings, refitted core')
    save(fig,'artificial_directivity.png')
    (OUT/'range_definition.json').write_text(json.dumps(dict(
        main_range_variants=names[:4],artificial_variants=names[4:],
        main_range='Pointwise min/max over first four complex extractions, converted to dB',
        additional_EM_solves=0,additional_fits=0),indent=2)+'\n')


if __name__=='__main__':main()
