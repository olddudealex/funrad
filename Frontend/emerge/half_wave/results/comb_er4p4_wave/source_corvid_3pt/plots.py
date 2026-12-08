"""Static scientific figures for the Obsidian half-wave study."""
import json
from pathlib import Path
import shutil
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from .analytical import response,db

HERE=Path(__file__).parent
VAULT=HERE.parents[2]/'Notes'/'FunRad'
ASSETS=VAULT/'Frontend'/'Coupler'/'assets'/'half_wave'
ASSETS.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.grid':True,'grid.alpha':.22,'figure.facecolor':'white',
                     'savefig.facecolor':'white','lines.linewidth':2})
COLORS=['#855ba5','#465867','#b55e32','#247c8c']


def save(fig,name):
    fig.tight_layout();fig.savefig(ASSETS/f'{name}.png',dpi=180,bbox_inches='tight');plt.close(fig)


def load(case,solver='corvid',points=11):
    root=HERE/'results'/case
    a=np.load(root/f'{solver}_{points}pt.npz')
    return a['f']/1e9,a['Smat50'],json.loads((root/f'{solver}_{points}pt.json').read_text())


def analytical():
    modes=json.loads((HERE/'modal_screen_er4p8.json').read_text())
    nominal=next(r for r in modes if r['gap']==.6 and r['grid_um']==5 and r['er']==4.8)
    freqs=np.linspace(5.3,6.3,1001)
    curves=db(response(freqs*1e9,nominal['length_mm'],nominal))
    fig,axes=plt.subplots(1,2,figsize=(12,4))
    for i,ax in enumerate(axes):
        for n in (0,1,2,3):ax.plot(freqs,curves[:,n],color=COLORS[n],label=f'$S_{{{n+1}1}}$')
        ax.axvspan(5.725,5.875,color='#dbe8a1',alpha=.5)
        ax.set(xlabel='Frequency (GHz)',ylabel='Magnitude (dB)',ylim=(-85,1),
               xlim=(5.3,6.3) if i==0 else (5.725,5.875),
               title='Uniform modal model: context' if i==0 else 'The actual 150 MHz design band')
        ax.legend(ncol=2)
    save(fig,'analytical_response')
    lengths=np.linspace(13,16,601);f=np.linspace(5.725,5.875,201)
    curves=db(response(f[:,None]*1e9,lengths[None,:],nominal))
    d=curves[...,3]-curves[...,2]
    fig,(ax,bx)=plt.subplots(1,2,figsize=(12,4.4))
    im=ax.pcolormesh(lengths,f,d,cmap='viridis',vmin=10,vmax=45,shading='auto')
    ax.axvline(nominal['length_mm'],color='w',ls='--',label='Maximise band minimum')
    ax.set(xlabel='Uniform coupled length (mm)',ylabel='Frequency (GHz)',title='Analytical forward directivity')
    fig.colorbar(im,ax=ax,label='Directivity (dB)')
    bx.plot(lengths,d.min(axis=0),label='Minimum across 150 MHz')
    bx.axvline(nominal['length_mm'],ls='--',color='#b55e32')
    bx.set(xlabel='Uniform coupled length (mm)',ylabel='Minimum directivity (dB)',title='Choose the whole band, not the deepest null')
    bx.annotate(f"{nominal['length_mm']:.3f} mm\n{nominal['Dmin']:.1f} dB",(nominal['length_mm'],nominal['Dmin']),
                xytext=(14.95,29),arrowprops=dict(arrowstyle='->'))
    save(fig,'analytical_length_map')
    # Compare process/material changes at a FIXED length on a consistent 10 µm grid.
    coarse=next(r for r in modes if r['gap']==.6 and r['grid_um']==10 and r['width']==.37 and r['er']==4.8)
    fig,axes=plt.subplots(1,3,figsize=(14,4))
    sets=[('FR-4 permittivity',[(r,f"εr = {r['er']}") for r in modes if r['grid_um']==10 and r['width']==.37 and r['gap']==.6]),
          ('Etched trace width',[(r,f"w = {r['width']:.2f} mm") for r in modes if r['grid_um']==10 and r['gap']==.6 and r['er']==4.8]),
          ('Etched gap',[(r,f"g = {r['gap']:.2f} mm") for r in modes if r['grid_um']==10 and .57<r['gap']<.63 and r['width']==.37 and r['er']==4.8])]
    f=np.linspace(5.725,5.875,301)
    for ax,(title,rows) in zip(axes,sets):
        for mode,label in rows:
            a=db(response(f*1e9,coarse['length_mm'],mode));ax.plot(f,a[:,3]-a[:,2],label=label)
        ax.set(xlabel='Frequency (GHz)',ylabel='Directivity (dB)',title=title,ylim=(15,65));ax.legend(fontsize=9)
    fig.suptitle('Analytical sensitivity — fixed physical length; one change at a time')
    save(fig,'analytical_sensitivity')
    # Gap versus coupling: geometrically extracted modes, each length optimised.
    chosen=[r for r in modes if r['er']==4.8 and r['width']==.37 and r['gap'] in (.25,.4,.6,.8) and
            r['grid_um']==(5 if r['gap'] in (.4,.6) else 10)]
    fig,ax=plt.subplots(figsize=(8,4))
    for r in chosen:
        a=db(response(f*1e9,r['length_mm'],r))
        ax.plot(f,a[:,3],label=f"g={r['gap']:.2f} mm; min D={r['Dmin']:.1f} dB")
    ax.set(xlabel='Frequency (GHz)',ylabel='Forward coupling S41 (dB)',title='Wider gap trades detector power for simpler, weaker coupling')
    ax.legend(fontsize=10);save(fig,'gap_tradeoff')
    return nominal


def fem_response(case,name=None):
    f,s,meta=load(case);a=db(s[:,:,0])
    comb=meta['parameters_mm'].get('geometry')=='original_comb'
    fig,axes=plt.subplots(2,2,figsize=(12,7))
    for i,ax in enumerate(axes.flat):
        ax.plot(f,a[:,i],'o-',color=COLORS[i],label=f'$S_{{{i+1}1}}$')
        titles=['Input reflection','Through transmission',
                'Near end: forward coupled' if comb else 'Near end: isolated',
                'Far end: isolated' if comb else 'Far end: forward coupled']
        ax.set(xlabel='Frequency (GHz)',ylabel='Magnitude (dB)',title=titles[i])
        ax.legend()
    fig.suptitle(f"3-D FEM — εr={meta['parameters_mm']['er']}; {len(f)} direct frequencies; 50 Ω")
    save(fig,name or f'{case}_sparameters')


def comparison(cases,name,title):
    fig,axes=plt.subplots(2,2,figsize=(12,7))
    for entry in cases:
        case,label=entry[:2]
        f,s,_=load(case,points=entry[2] if len(entry)>2 else 11);a=db(s[:,:,0]);d=a[:,3]-a[:,2]
        for ax,yy in zip(axes.flat,[d,a[:,3],a[:,0],a[:,1]]):ax.plot(f,yy,'o-',label=label,ms=4)
    for ax,t,y in zip(axes.flat,['Forward directivity','Forward coupling','Input reflection','Through transmission'],
                        ['D (dB)','S41 (dB)','S11 (dB)','S21 (dB)']):
        ax.set(xlabel='Frequency (GHz)',ylabel=y,title=t);ax.legend(fontsize=9)
    fig.suptitle(title);save(fig,name)


def field_picture(case):
    p=HERE/'results'/case/'corvid_11pt_fields.npz'
    if not p.exists():return
    a=np.load(p);x,y=a['x'],a['y'];e=a['Ez']
    magnitude=np.sqrt(abs(a['Ex'])**2+abs(a['Ey'])**2+abs(e)**2)
    ref=np.nanmax(magnitude)
    fig,axes=plt.subplots(2,1,figsize=(13,5.5))
    im=axes[0].pcolormesh(x,y,20*np.log10(np.maximum(magnitude/ref,1e-5)),cmap='inferno',vmin=-45,vmax=0,shading='auto')
    fig.colorbar(im,ax=axes[0],label='|E| relative to peak (dB)')
    im=axes[1].pcolormesh(x,y,e.real/ref,cmap='RdBu_r',vmin=-1,vmax=1,shading='auto')
    fig.colorbar(im,ax=axes[1],label='Re(Ez) / peak |E|')
    for ax in axes:ax.set(xlabel='x (mm)',ylabel='y (mm)',aspect='equal')
    axes[0].set_title(f"Actual FEM field at {float(a['f'])/1e9:.3f} GHz, z={float(a['z_mm']):.4f} mm; P1 excited")
    axes[1].set_title('Real vertical field at one RF phase — colour reversal is phase, not a power null')
    save(fig,f'{case}_fields')


def modal_cancellation(cases):
    fig,axes=plt.subplots(1,len(cases),figsize=(6*len(cases),4.6),squeeze=False)
    for ax,(case,label) in zip(axes.flat,cases):
        f,s,_=load(case);s=s[np.argmin(abs(f-5.8))]
        even=(s[0,0]+s[2,0])/2
        odd=-(s[0,0]-s[2,0])/2
        total=even+odd
        vectors=[(0j,even,'#a45232','Even reflection / 2'),
                 (0j,odd,'#367d9e','−Odd reflection / 2'),
                 (0j,total,'#744d91','Sum = S31')]
        for origin,vec,color,lab in vectors:
            ax.annotate('',xy=((origin+vec).real,(origin+vec).imag),xytext=(origin.real,origin.imag),
                        arrowprops=dict(arrowstyle='->',color=color,lw=2.5,mutation_scale=18))
            ax.plot([],[],color=color,label=lab)
        ax.axhline(0,color='.7',lw=.8);ax.axvline(0,color='.7',lw=.8)
        ax.set(aspect='equal',xlim=(-.020,.020),ylim=(-.020,.020),xlabel='Real wave amplitude',ylabel='Imaginary wave amplitude',
               title=f'{label}\nS31 = {float(db(total)):.1f} dB at 5.8 GHz')
        ax.legend(fontsize=9,loc='lower right')
    fig.suptitle('Actual FEM even/odd reflections — the isolated output is their vector difference')
    save(fig,'modal_cancellation')


def solver_check(case='wide_wave_line_pec',reference='wide_wave_line_sparta'):
    f,s,meta=load(case,points=1);_,t,ref=load(reference,'sparta',1)
    a=s[np.argmin(abs(f-5.8))]
    fig,axes=plt.subplots(1,3,figsize=(13,4))
    n=a.shape[0];x=np.arange(n);w=.36
    axes[0].bar(x-w/2,db(a[:,0]),w,label='CORVID, rtol 1e−9')
    axes[0].bar(x+w/2,db(t[0,:,0]),w,label='SPARTA, direct')
    axes[0].set(xticks=x,xticklabels=[f'S{i+1}1' for i in x],ylabel='Magnitude (dB)',title='Same line-control mesh, 5.8 GHz');axes[0].legend(fontsize=9)
    delta=abs(a-t[0])
    im=axes[1].imshow(np.log10(np.maximum(delta,1e-15)),vmin=-13,vmax=-8,cmap='magma')
    labels=[f'P{i+1}' for i in x]
    axes[1].set(xticks=x,xticklabels=labels,yticks=x,yticklabels=labels,title='Full complex S-matrix difference')
    fig.colorbar(im,ax=axes[1],label='log10 |ΔS|')
    axes[2].bar(['CORVID\n1 frequency','SPARTA\n1 frequency'],[meta['peak_RAM_GB'],ref['peak_RAM_GB']],color=['#367d9e','#b55e32'])
    axes[2].set(ylabel='Peak process working set (GB)',title='Recorded memory on this PC')
    save(fig,'solver_check')


def material_plot():
    data=json.loads((HERE/'material_screen.json').read_text())
    r=data['single_line']
    fig,ax=plt.subplots(figsize=(8,4))
    ax.plot([a['er'] for a in r],[a['eps_eff'] for a in r],'o-',label='2-D single 0.37 mm line')
    ax.axhspan(3.34,3.45,color='#91b88b',alpha=.3,label='Measured phase-ratio estimates')
    ax.axvline(4.4,color='#b55e32',ls='--',label='Historical simulation Dk')
    ax.axvline(4.8,color='#367d9e',ls=':',label='Higher-Dk FEM check')
    ax.set(xlabel='Assumed bulk FR-4 εr',ylabel='Single-line effective permittivity',
           title='The coupon delay suggests testing a higher Dk')
    ax.legend(fontsize=9);save(fig,'material_fit')


def phase_animation(case):
    from PIL import Image
    import io
    a=np.load(HERE/'results'/case/'corvid_11pt_fields.npz')
    e=a['Ez'];scale=np.nanmax(abs(e));frames=[]
    fig,ax=plt.subplots(figsize=(10,2.7),dpi=110)
    im=ax.imshow(e.real/scale,origin='lower',extent=(a['x'].min(),a['x'].max(),a['y'].min(),a['y'].max()),
                 aspect='equal',cmap='RdBu_r',vmin=-1,vmax=1)
    ax.set(xlabel='x (mm)',ylabel='y (mm)')
    fig.colorbar(im,ax=ax,label='Re(Ez · exp(jφ)) / peak |Ez|',fraction=.02)
    title=ax.set_title('')
    for angle in np.linspace(0,2*np.pi,24,endpoint=False):
        im.set_data(np.real(e*np.exp(1j*angle))/scale)
        title.set_text(f'Actual 5.8 GHz FEM field; P1 excited — RF phase {np.degrees(angle):.0f}°')
        fig.tight_layout();buf=io.BytesIO();fig.savefig(buf,format='png');buf.seek(0)
        frames.append(Image.open(buf).convert('P',palette=Image.Palette.ADAPTIVE))
    frames[0].save(ASSETS/'rf_phase.gif',save_all=True,append_images=frames[1:],duration=80,loop=0)
    plt.close(fig)


def search_plot(cases):
    fig,(ax,bx)=plt.subplots(1,2,figsize=(12,4))
    for i,(case,n,label) in enumerate(cases):
        f,s,_=load(case,points=n);a=db(s[:,:,0]);d=a[:,3]-a[:,2]
        ax.plot(f,d,'o-',label=label)
        bx.scatter(i,d.min(),s=80,color=COLORS[i])
        bx.annotate(label,(i,d.min()),xytext=(0,12),textcoords='offset points',ha='center')
    ax.set(xlabel='Frequency (GHz)',ylabel='Directivity (dB)',title='FEM length search');ax.legend()
    bx.set(xticks=range(len(cases)),xticklabels=[f'Trial {i+1}' for i in range(len(cases))],ylabel='Minimum sampled directivity (dB)',
           title='Length choices in the revised model');save(fig,'fem_search')


def smith_chart(cases):
    fig,ax=plt.subplots(figsize=(6,6))
    t=np.linspace(0,2*np.pi,1000)
    ax.plot(np.cos(t),np.sin(t),color='.45',lw=1)
    for r in (.2,.5,1,2,5):
        z=r+1j*np.linspace(-50,50,3000);g=(z-1)/(z+1)
        ax.plot(g.real,g.imag,color='.8',lw=.6)
    for x in (-5,-2,-1,-.5,-.2,.2,.5,1,2,5):
        z=np.linspace(0,50,3000)+1j*x;g=(z-1)/(z+1)
        ax.plot(g.real,g.imag,color='.8',lw=.6)
    for entry in cases:
        case,label=entry[:2]
        f,s,_=load(case,points=entry[2] if len(entry)>2 else 11);g=s[:,0,0];ax.plot(g.real,g.imag,'o-',label=label)
        i=np.argmin(abs(f-5.8))
        ax.annotate('5.8 GHz',(g[i].real,g[i].imag),xytext=(20,-20),textcoords='offset points',arrowprops=dict(arrowstyle='->'))
    ax.set(xlim=(-.12,.12),ylim=(-.12,.12),aspect='equal',xlabel='Re Γ',ylabel='Im Γ',
           title='Input reflection — centre of the 50 Ω Smith chart')
    ax.axhline(0,color='.7',lw=.6);ax.axvline(0,color='.7',lw=.6);ax.legend(fontsize=9)
    save(fig,'smith_chart')


def bidirectional(case='wide_p5p0'):
    f,s,_=load(case)
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    axes[0].plot(f,db(s[:,3,0]),'o-',label='P1 → P4: forward sample')
    axes[0].plot(f,db(s[:,2,1]),'x--',label='P2 → P3: reverse sample')
    axes[0].set(xlabel='Frequency (GHz)',ylabel='Sampling transmission (dB)',title='Both propagation directions')
    axes[1].plot(f,db(s[:,3,0])-db(s[:,2,0]),'o-',label='Forward: S41 / S31')
    axes[1].plot(f,db(s[:,2,1])-db(s[:,3,1]),'x--',label='Reverse: S32 / S42')
    axes[1].set(xlabel='Frequency (GHz)',ylabel='Directivity (dB)',title='Forward and reverse discrimination')
    for ax in axes:ax.legend(fontsize=9)
    save(fig,'bidirectional')


def power_audit(cases):
    fig,ax=plt.subplots(figsize=(8,4))
    for case,label in cases:
        _,s,_=load(case,points=1)
        ax.plot(np.arange(1,s.shape[1]+1),np.sum(abs(s[0])**2,axis=0),'o-',label=label)
    ax.axhline(1,color='#333333',ls='--',label='Required for a closed lossless four-port')
    ax.set(xticks=[1,2,3,4],xlabel='Excited port',ylabel=r'$\sum_i |S_{ij}|^2$',
           title='Lossless energy-balance audit at 5.8 GHz',ylim=(.94,1.005))
    ax.legend(fontsize=9);save(fig,'power_audit')


def feed_check(nominal,long_feed,extension):
    from .deembed import remove_identical_lines,add_identical_lines
    f,s,_=load(nominal)
    g,t,_=load(long_feed,points=3)
    h,e,_=load(extension,points=3)
    assert np.allclose(g,h)
    corrected=remove_identical_lines(t,e)
    np.testing.assert_allclose(add_identical_lines(corrected,e),t,atol=1e-12)
    idx=[np.argmin(abs(f-v)) for v in g]
    d0=db(s[idx,3,0])-db(s[idx,2,0])
    dc=db(corrected[:,3,0])-db(corrected[:,2,0])
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    for freq,a,label in [(f,s,'3.0 mm feeds'),(g,t,'4.5 mm feeds: outer planes'),
                          (g,corrected,'4.5 mm feeds: remove extra 1.5 mm')]:
        axes[0].plot(freq,db(a[:,3,0])-db(a[:,2,0]),'o-',label=label)
        axes[1].plot(freq,db(a[:,3,0]),'o-',label=label)
    axes[0].set(xlabel='Frequency (GHz)',ylabel='Directivity (dB)',title='Compare the same reference planes')
    axes[1].set(xlabel='Frequency (GHz)',ylabel='Coupling S41 (dB)',title='Remove line loss and mismatch, not just phase')
    for ax in axes:ax.legend(fontsize=8)
    save(fig,'feed_length_check')
    return dict(D=float(np.max(abs(d0-dc))),S=float(np.max(abs(s[idx]-corrected))),
                centreline_reflection_db=float(db(e[1,0,0])))


if __name__=='__main__':
    analytical()
