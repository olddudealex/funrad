/* Educational model. All levels refer to z=I+jQ at one baseband reference plane. */
(function(){
'use strict';
const SIM=window.simulatorSnapshot;
const FS=SIM.sample_rate_hz, SLOPE=SIM.chirp_bandwidth_hz/SIM.chirp_duration_s, C0=299792458;
const DAC_SPAN=10; // Assumption: ±0.5 V correction before ×10 waveform gain = ±5 V at the ADC.
// Isolation controls are TOTAL connector-to-connector values; SIM.leakage_v belongs to SIM.leakage_loss_db.
const leakageAt=iso=>SIM.leakage_v*10**(-(iso-SIM.leakage_loss_db)/20);
const dacCode=(x,q)=>Math.max(-DAC_SPAN/2,Math.min(DAC_SPAN/2-q,Math.round(x/q)*q));
const $=id=>document.getElementById(id);
const pow=d=>10**(d/10), db=p=>10*Math.log10(Math.max(p,1e-24));
const add=(a,b)=>[a[0]+b[0],a[1]+b[1]], sub=(a,b)=>[a[0]-b[0],a[1]-b[1]];
const mul=(a,b)=>[a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0]];
const scale=(a,s)=>[a[0]*s,a[1]*s], mag2=a=>a[0]**2+a[1]**2;
const cis=a=>[Math.cos(a),Math.sin(a)];
const sinc=x=>Math.abs(x)<1e-10?1:Math.sin(Math.PI*x)/(Math.PI*x);
function dirichlet(f,n,fs=FS){return scale(cis(Math.PI*f*(n-1)/fs),sinc(n*f/fs)/sinc(f/fs));}
function windowFT(f,n,w,fs=FS){
  const d=dirichlet(f,n,fs);
  return w==='rect'?d:sub(d,scale(add(dirichlet(f+fs/n,n,fs),dirichlet(f-fs/n,n,fs)),.5));
}
let combinedKey='', sweepKey='';
function combinedExperiment(sweepRange){
 const computing=typeof sweepRange==='number';
 const ids=['Range','Obs','Iso','Delay','Amp','Phase','TargetPhase','Noise','Dac'],v=ids.map(k=>+$('cx'+k).value),key=v.join(',')+':'+$('rcs').value+':'+$('combinedPlot-yscale').value;
 ids.forEach((k,i)=>{const out=$('cx'+k+'Value');if(out)out.textContent=k==='Obs'?v[i]+' · '+(v[i]/FS*1e6).toFixed(1)+' µs':k==='Noise'?(v[i]*1000).toFixed(1)+' mV':String(v[i])+({Range:' m',Iso:' dB',Delay:' ns',Amp:' %',Phase:'°',TargetPhase:'°'}[k]||'');});
 if(!computing&&key===combinedKey)return Promise.resolve();if(!computing)combinedKey=key;
 if(computing)v[0]=sweepRange;
 const [range,n,iso,delay,amp,phase,tp,sigma,dac]=v,fl=SLOPE*delay*1e-9,ft=2*SLOPE*range/C0;
 const a=leakageAt(iso),at=SIM.target_v*(SIM.target_range_m/range)**2*10**(+($('rcs').value)/20),q=DAC_SPAN/16384;
 const correction=scale(dirichlet(fl,n),a).map(x=>dac?dacCode(x,q):0),drift=scale(cis(phase*Math.PI/180),1+amp/100);
 let seed=12345;function uniform(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return(seed+.5)/4294967296;}function noiseSample(){return sigma*Math.sqrt(-2*Math.log(uniform()))*Math.cos(2*Math.PI*uniform());}
 const before=[],after=[],target=[];let clips=0,calClips=0;const high=SIM.adc_peak_v-2*SIM.adc_peak_v/2**SIM.adc_bits;
 for(let i=0;i<n;i++){
 const l=scale(cis(2*Math.PI*fl*i/FS),a),t=scale(cis(2*Math.PI*ft*i/FS+tp*Math.PI/180),at);
 const cal=sub(l,correction).map(x=>x+noiseSample()),live=sub(add(mul(l,drift),t),correction).map(x=>x+noiseSample());
 if(cal.some(x=>x < -SIM.adc_peak_v||x>high))calClips++;
 if(live.some(x=>x < -SIM.adc_peak_v||x>high))clips++;
 const y=live.map(adcQuantize);before.push(y);after.push(sub(y,cal.map(adcQuantize)));target.push(t);
 }
 const ranges=grid(0,5,500),spectra=[before,after,target].map(()=>[]);
 const weights=Array.from({length:n},(_,i)=>.5-.5*Math.cos(2*Math.PI*i/n)),sw=weights.reduce((a,b)=>a+b,0);
 for(const r of ranges){const angle=-2*Math.PI*(2*SLOPE*r/C0)/FS,cr=Math.cos(angle),ci=Math.sin(angle);let pr=1,pi=0,br=0,bi=0,ar=0,ai=0;
 for(let i=0;i<n;i++){const wr=weights[i]*pr,wi=weights[i]*pi;
 br+=before[i][0]*wr-before[i][1]*wi;bi+=before[i][0]*wi+before[i][1]*wr;
 ar+=after[i][0]*wr-after[i][1]*wi;ai+=after[i][0]*wi+after[i][1]*wr;
 const next=pr*cr-pi*ci;pi=pr*ci+pi*cr;pr=next;}
 spectra[0].push((br*br+bi*bi)/(sw*sw));spectra[1].push((ar*ar+ai*ai)/(sw*sw));spectra[2].push(at*at*mag2(windowFT(ft-2*SLOPE*r/C0,n,'hann')));}
 const peaks=spectra.slice(0,2).map(a=>ranges[a.indexOf(Math.max(...a))]);
 if(computing)return {range,peaks,clips,calClips};
 $('combinedReadout').textContent=`True range ${range.toFixed(2)} m. Peak before digital subtraction: ${peaks[0].toFixed(2)} m (error ${(peaks[0]-range).toFixed(2)} m); after: ${peaks[1].toFixed(2)} m (error ${(peaks[1]-range).toFixed(2)} m). Live samples outside ADC rails: ${(100*clips/n).toFixed(2)}%; calibration: ${(100*calClips/n).toFixed(2)}%. ${clips||calClips?'CLIPPING: digital subtraction cannot restore the original signal.':'No ADC overload in these records.'}`;
 window.combinedState={peaks,range,clips,calClips};
 const jobs=[];
 const sk=v.slice(1).join(',')+':'+$('rcs').value;
 if(sk!==sweepKey){sweepKey=sk;const results=Array.from({length:50},(_,i)=>combinedExperiment((i+1)/10));window.rangeSweepState=results;
 const x=results.map(r=>r.range),traces=[0,1].map(j=>trace(x,results.map(r=>r.peaks[j]-r.range),j?'After digital subtraction':'Before digital subtraction',j?'#007b70':'#ac4d00'));
 traces.push(trace(x,results.map(()=>0),'Zero error','#8b95a5','dash'));
 const clipped=results.filter(r=>r.clips||r.calClips);traces.push({...trace(clipped.map(r=>r.range),clipped.map(r=>r.peaks[1]-r.range),'ADC clipping · after subtraction','#c42e62','solid',true),marker:{symbol:'x',size:9,color:'#c42e62'}});
 jobs.push(plot('rangeErrorPlot',traces,'True target range (m)','Estimated range − true range (m)',{height:390}));}
 jobs.push(plot('combinedPlot',spectra.map((a,j)=>trace(ranges,a.map(db),['Combined ADC · before digital subtraction','Combined ADC · after digital subtraction','Target alone · analog reference'][j],['#ac4d00','#007b70','#c42e62'][j])),'Apparent range (m)','Tone-equivalent amplitude (dBV)',{height:390}));return Promise.all(jobs);
}
function params(){return {n:+$('samples').value,w:$('window').value,tau:+$('delay').value*1e-9,
  injection:$('injection').checked,iso:+$('isolation').value,bits:+$('bits').value,range:+$('range').value,rcs:+$('rcs').value,
  flicker:+$('flicker').value,extra:$('extra').checked,am:$('am').checked,dac:$('dacnoise').checked,
  servo:+$('servo').value};}
function model(p){
  const a=[leakageAt(p.iso),0];
  const fl=SLOPE*p.tau, ft=2*SLOPE*p.range/C0, at=scale(cis(80*Math.PI/180),SIM.target_v*(SIM.target_range_m/p.range)**2*10**(p.rcs/20));
  const mean=mul(a,dirichlet(fl,p.n)), q=p.bits?DAC_SPAN/(2**p.bits):0;
  const correction=p.injection?(q?mean.map(x=>dacCode(x,q)):mean.slice()):[0,0];
  return {a,fl,ft,at,mean,q,correction,df:FS/p.n,enbw:(p.w==='hann'?1.5:1)*FS/p.n};
}
function leakSpectrum(f,p,m,after){const v=mul(m.a,windowFT(m.fl-f,p.n,p.w));return after?sub(v,mul(m.correction,windowFT(-f,p.n,p.w))):v;}
function targetSpectrum(f,p,m){return mul(m.at,windowFT(m.ft-f,p.n,p.w));}
function adcQuantize(v){const q=2*SIM.adc_peak_v/(2**SIM.adc_bits),x=v/q,lo=Math.floor(x);const rounded=x-lo===.5?(lo%2===0?lo:lo+1):Math.round(x);return Math.max(-(2**(SIM.adc_bits-1)),Math.min(2**(SIM.adc_bits-1)-1,rounded))*q;}
function adcExperiment(p,m){
 const ramps=+$('adcRamps').value;
 const time=[],raw=[],corrected=[],digitized=[],digitizedAfter=[];let beforeClips=0,afterClips=0;
 for(let k=0;k<p.n*ramps;k++){
  const ramp=Math.floor(k/p.n),t=(k%p.n)/FS,v=add(mul(m.a,cis(2*Math.PI*m.fl*t)),mul(m.at,cis(2*Math.PI*m.ft*t))),after=sub(v,m.correction);
  if(k&&k%p.n===0){time.push(null);raw.push(null);corrected.push(null);digitized.push(null);digitizedAfter.push(null);}
  time.push((ramp*SIM.chirp_duration_s+t)*1e6);raw.push(v[0]);corrected.push(after[0]);digitized.push(adcQuantize(v[0]));digitizedAfter.push(adcQuantize(after[0]));
  const high=SIM.adc_peak_v-2*SIM.adc_peak_v/(2**SIM.adc_bits);
  if(v.some(x=>x < -SIM.adc_peak_v||x>high))beforeClips++;
  if(after.some(x=>x < -SIM.adc_peak_v||x>high))afterClips++;
 }
 $('adcReadout').textContent=`TX–RX isolation ${p.iso} dB, connector to connector (saved simulator value: ${SIM.leakage_loss_db} dB). Predicted leakage magnitude at ADC input ${Math.sqrt(mag2(m.a)).toFixed(3)} V. ADC limits −${SIM.adc_peak_v} to ${(SIM.adc_peak_v-2*SIM.adc_peak_v/(2**SIM.adc_bits)).toFixed(4)} V per channel. Samples outside the code rails (I or Q): ${(100*beforeClips/(p.n*ramps)).toFixed(1)}% before correction; ${(100*afterClips/(p.n*ramps)).toFixed(1)}% with selected DAC state. This reconstruction excludes filter startup, analog compression and random noise.`;
 window.adcState={beforeClips,afterClips,raw,digitized,digitizedAfter};
 return plot('adcPlot',[trace(time,raw,'I input, no correction','#2863be'),trace(time,digitized,'I ADC output, no correction','#ac4d00','dash'),trace(time,corrected,'I input, selected DAC state','#007b70'),trace(time,digitizedAfter,'I ADC output, selected DAC state','#c42e62','dot'),trace(time,time.map(()=>SIM.adc_peak_v),'Positive input limit','#697400','dash'),trace(time,time.map(()=>-SIM.adc_peak_v),'Negative input limit','#697400','dash')],'Time across ramps (µs)','ADC-referred differential voltage (V)',{height:390,...rampLayout(ramps,p.n)});
}
function rampLayout(ramps,n){
 const period=SIM.chirp_duration_s*1e6;
 return {xrange:[0,ramps*period],shapes:Array.from({length:ramps},(_,r)=>({type:'rect',xref:'x',yref:'paper',x0:r*period,x1:r*period+n/FS*1e6,y0:0,y1:1,fillcolor:'rgba(40,99,190,0.06)',line:{width:0},layer:'below'})),annotations:Array.from({length:ramps},(_,r)=>({x:(r+.5)*period,y:1,xref:'x',yref:'paper',text:'Ramp '+(r+1),showarrow:false,yanchor:'bottom',font:{size:10}}))};
}
function noise(f,p,m){
  const nu=Math.abs(f-m.fl), u=Math.max(nu,100);
  const commonMask=pow(-85)*(1e4/u)**3+pow(-145);
  const common=mag2(m.a)*commonMask*4*Math.sin(Math.PI*nu*p.tau)**2;
  const extra=p.extra?mag2(m.a)*pow(-110)*(1e4/u)**2:0;
  const am=p.am?mag2(m.a)*pow(-125)*(1e4/u):0;
  return [pow(-140),pow(-140)*p.flicker/Math.max(Math.abs(f),100),common,extra,am,p.injection&&p.dac?pow(-145):0];
}
const colors=['#52657e','#ac4d00','#7858b3','#c42e62','#007d85','#697400'];
const config={responsive:true,displaylogo:false,toImageButtonOptions:{format:'png',scale:2},modeBarButtonsToRemove:['lasso2d','select2d']};
function trace(x,y,name,color,dash='solid',markers=false){return {x,y,name,type:'scatter',mode:markers?'markers':'lines',marker:{size:7,color},line:{color,width:2,dash},hovertemplate:'%{x:.4g}<br>%{y:.2f}<extra>'+name+'</extra>'};}
function plot(id,data,xlabel,ylabel,opts={}){
  const linear=$(id+'-yscale')?.value==='linear';
  const logX=$(id+'-xscale')?$(id+'-xscale').value==='log':!!opts.log;
  let unit=id==='rangeErrorPlot'?'m':['tonePlot','combinedPlot'].includes(id)?'dBV':['processingPlot','paddingPlot'].includes(id)?'dB':['timePlot','adcPlot'].includes(id)?'V':'dB re 1 V²/Hz';
  if(linear){
    const amplitude=['tonePlot','combinedPlot','processingPlot','paddingPlot'].includes(id);
    unit=['tonePlot','combinedPlot'].includes(id)?'V':amplitude?'V/V':'V²/Hz';
    ylabel=['tonePlot','combinedPlot'].includes(id)?'Tone magnitude (V)':amplitude?'Magnitude / reference amplitude (V/V)':'Two-sided PSD (V²/Hz)';
    data=data.map(t=>({...t,y:t.y.map(v=>v===null?null:v<=-240?0:10**(v/(amplitude?20:10)))}));
  }
  data=data.map(t=>({...t,hovertemplate:'%{x:.5g}<br>%{y:.5g} '+unit+'<extra>'+t.name+'</extra>'}));
  const host=$(id);
  let live=$(id+'-live');
  if(!live){live=document.createElement('div');live.id=id+'-live';live.className='plot-live';host.appendChild(live);}
  return Plotly.react(live,data,{height:opts.height||385,margin:{l:75,r:25,t:85,b:65},paper_bgcolor:'#ffffff',plot_bgcolor:'#ffffff',font:{family:'Arial, sans-serif',color:'#243449',size:12},
    shapes:opts.shapes||[],annotations:opts.annotations||[],legend:{orientation:'h',x:0,y:1.22,font:{size:11}},hovermode:'closest',uirevision:id+':'+linear+':'+logX+':'+JSON.stringify(opts.xrange),
    xaxis:{title:{text:xlabel},gridcolor:'#e7edf3',type:logX?'log':'linear',...(opts.xrange?{range:opts.xrange}:{})},
    yaxis:{title:{text:ylabel},gridcolor:'#e7edf3',...(linear?{autorange:true,rangemode:'tozero',exponentformat:'e'}:opts.yrange?{range:opts.yrange}:{})}},config).then(()=>{host.classList.add('plot-ready');});
}
function grid(a,b,n){if(n===0)return [a];return Array.from({length:n+1},(_,i)=>a+(b-a)*i/n);}
function fmt(x,d=2){return x.toFixed(d);}
function paddingExperiment(){
 const fs=+$('padRate').value,requested=+$('padObs').value*1e-6;
 const n=Math.max(2,Math.round(fs*requested)),tobs=n/fs,w=$('padWindow').value,pad=+$('padFactor').value;
 const leak=+$('padLeak').value,phase=+$('padPhase').value*Math.PI/180;
 const step=C0*fs/(2*SLOPE*n*pad),ranges=[.5,.7],dense=grid(-4,5,1000);
 const bins=grid(Math.ceil(-4/step),Math.floor(5/step),Math.floor(5/step)-Math.ceil(-4/step)).map(k=>k*step);
 const traces=[],estimates=[];
 ranges.forEach((r,i)=>{
  const spectrum=x=>mag2(add(windowFT(2*SLOPE*(r-x)/C0,n,w,fs),mul(scale(cis(phase),leak),windowFT(-2*SLOPE*x/C0,n,w,fs))));
  const values=bins.map(spectrum);let best=0;values.forEach((v,k)=>{if(v>values[best])best=k;});
  estimates.push(bins[best]);const color=i?'#c42e62':'#2863be';
  traces.push(trace(dense,dense.map(x=>db(spectrum(x))),r+' m record',color));
  traces.push(trace(bins,values.map(db),r+' m FFT samples',color,'solid',true));
 });
 $('paddingReadout').textContent=`Actual observation ${(tobs*1e6).toFixed(3)} µs at ${(fs/1e6).toFixed(2)} MS/s; observed bandwidth ${(SLOPE*tobs/1e6).toFixed(3)} MHz. ${n} acquired samples; ${pad*n} transform points (×${pad} padding). Grid spacing ${(100*step).toFixed(3)} cm. Isolated-tone grid rounding bound ±${(50*step).toFixed(3)} cm. Estimated range change ${(100*(estimates[1]-estimates[0])).toFixed(3)} cm; true change 20 cm. ${leak?'Residual DC is present: the half-grid bound is NOT a bound on total error.':'No noise or residual leakage: errors here are grid rounding only.'}`;
 $('paddingResults').innerHTML=ranges.map((r,i)=>`<tr><td>${r.toFixed(3)} m</td><td>${estimates[i].toFixed(5)} m</td><td>${(100*(estimates[i]-r)).toFixed(3)} cm</td></tr>`).join('');
 window.paddingState={n,fs,tobs,pad,step,estimates,leak};
 return plot('paddingPlot',traces,'Apparent range from frequency (m)','Magnitude relative to target amplitude (dB)',{yrange:[-60,25]});
}
function render(){
 const p=params(),m=model(p), jobs=[];
 $('injectionStatus').textContent=p.injection?'ON — calibrated DC correction applied.':'OFF — injection path bypassed; no DC correction or DAC output noise.';
 $('bits').disabled=!p.injection;$('dacnoise').disabled=!p.injection;
 $('delayValue').textContent=fmt(p.tau*1e9,2)+' ns';$('isolationValue').textContent=p.iso+' dB';
 $('rcsValue').textContent=$('rcs').value+' dBsm';
 $('rangeValue').textContent=fmt(p.range,2)+' m';$('flickerValue').textContent=(p.flicker/1000)+' kHz';$('servoValue').textContent=p.servo+' Hz';
 document.querySelectorAll('[data-control]').forEach(e=>{const source=$(e.dataset.control);e.value=source.value;e.checked=source.checked;e.disabled=source.disabled;});
 document.querySelectorAll('[data-mirror-output]').forEach(e=>{e.textContent=$(e.dataset.mirrorOutput).textContent;});
 $('facts').innerHTML=`<span><b>${fmt(p.n/FS*1e6,2)} µs</b> observation</span><span><b>${fmt(m.df,2)} Hz</b> FFT spacing</span><span><b>${fmt(m.enbw,2)} Hz</b> ENBW</span><span><b>${fmt(C0*m.df/(2*SLOPE),3)} m</b> range-bin spacing</span>`;
 const residual=mag2(sub(m.mean,m.correction)), afterEnergy=mag2(m.a)*(1-mag2(dirichlet(m.fl,p.n)))+residual;
 $('heldReadout').textContent=`DAC injection ${p.injection?"ON":"OFF"}. Leakage beat ${fmt(m.fl,1)} Hz; target beat ${fmt(m.ft,1)} Hz. Before: leakage magnitude ${fmt(Math.sqrt(mag2(m.a)),4)} V. Held I/Q correction: (${fmt(m.correction[0],6)}, ${fmt(m.correction[1],6)}) V. Residual leakage record RMS: ${Math.sqrt(Math.max(0,afterEnergy)).toExponential(3)} V; reduction ${afterEnergy<1e-24?'ideal zero':fmt(db(afterEnergy/mag2(m.a)),1)+' dB'}.`;
 const ramps=+$('timeRamps').value,tt=grid(0,(p.n-1)/FS,400),time=[],vals=[];
 for(let r=0;r<ramps;r++){if(r){time.push(null);vals.push([null,null]);}for(const t of tt){time.push((r*SIM.chirp_duration_s+t)*1e6);vals.push(mul(m.a,cis(2*Math.PI*m.fl*t)));}}
 jobs.push(plot('timePlot',[trace(time,vals.map(v=>v[0]),'I before','#2863be'),trace(time,vals.map(v=>v[1]),'Q before','#ae5400'),trace(time,vals.map(v=>v[0]===null?null:v[0]-m.correction[0]),p.injection?'I after DAC':'I output (DAC off)','#007b70','dash'),trace(time,vals.map(v=>v[1]===null?null:v[1]-m.correction[1]),p.injection?'Q after DAC':'Q output (DAC off)','#9d3679','dash')],'Time across ramps (µs)','Voltage (V)',{height:330,...rampLayout(ramps,p.n)}));
 const upper=Math.max(24000,m.ft*1.3),f=grid(-12000,upper,1800), fk=f.map(v=>v/1000), bins=grid(-Math.floor(12000/m.df),Math.floor(upper/m.df),Math.floor(12000/m.df)+Math.floor(upper/m.df)).map(k=>k*m.df);
 jobs.push(plot('tonePlot',[
 trace(fk,f.map(v=>db(mag2(leakSpectrum(v,p,m,false)))),'Leakage before','#2863be'),
 trace(fk,f.map(v=>db(mag2(leakSpectrum(v,p,m,true)))),p.injection?'Leakage after held DAC':'Leakage output (DAC off)','#007b70','dash'),
 trace(fk,f.map(v=>db(mag2(targetSpectrum(v,p,m)))),'Target alone (unchanged)','#c42e62'),
 trace(bins.map(v=>v/1000),bins.map(v=>db(mag2(leakSpectrum(v,p,m,false)))),'Native FFT bins: leakage before','#243449','solid',true)
 ],'Baseband frequency (kHz)','Unclipped analog tone-equivalent level (dBV)',{yrange:[-150,20]}));
 const nf=Array.from({length:500},(_,i)=>100*10**(3*i/499)), components=nf.map(v=>noise(v,p,m));
 const names=['Additive white','Additive flicker','Common-LO phase noise','Independent phase noise','Leakage AM noise','DAC output noise'];
 jobs.push(plot('noisePlot',names.map((name,i)=>trace(nf,components.map(v=>v[i]>0?db(v[i]):null),name,colors[i])),'Positive baseband frequency (Hz; absolute frequency, not offset)','Two-sided PSD (dB re 1 V²/Hz)',{log:true,yrange:[-210,-40]}));
 const sym=grid(-20000,20000,800), sy=sym.map(v=>v/1000);
 const pre=sym.map(v=>noise(v,p,m).slice(0,5).reduce((a,b)=>a+b,0));
 const post=sym.map((v,i)=>pre[i]+noise(v,p,m)[5]);
 jobs.push(plot('noiseAfterPlot',[trace(sy,pre.map(db),'Before DAC: stochastic noise','#2863be'),trace(sy,post.map(db),p.injection?'After held DAC: stochastic noise':'DAC off: stochastic noise','#007b70','dash')],'Baseband frequency (kHz)','Two-sided PSD (dB re 1 V²/Hz)',{yrange:[-150,-50],height:330}));
 const xx=grid(0,4,600), demean=xx.map(x=>{
   const ft=x*FS/p.n;
   return db(mag2(sub([1,0],mul(dirichlet(ft,p.n),windowFT(-ft,p.n,p.w)))));
 });
 jobs.push(plot('processingPlot',[trace(xx,xx.map(()=>0),'Held target-free calibration','#007b70'),trace(xx,demean,'Same-record mean subtraction','#c42e62'),trace(xx,xx.map(x=>db((x*m.df)**2/((x*m.df)**2+p.servo**2))),'Continuous first-order servo','#7858b3','dash')],'Target frequency × observation time (fᵦ Tobs)','Response at true tone frequency (dB)',{yrange:[-60,3],height:345}));
 const sf=Array.from({length:500},(_,i)=>10*10**(4*i/499));
 // Isolate the servo effect: additive upstream white + 1/f only; downstream floor is independent.
 const upstream=sf.map(f=>pow(-140)*(1+p.flicker/Math.max(f,100)));
 const filtered=sf.map((f,i)=>upstream[i]*f*f/(f*f+p.servo*p.servo));
 const downstream=pow(-150), servoTotal=filtered.map(v=>v+downstream);
 jobs.push(plot('servoPlot',[trace(sf,upstream.map(db),'Upstream white + flicker','#ac4d00'),trace(sf,filtered.map(db),'After continuous servo','#7858b3'),trace(sf,servoTotal.map(db),'Plus downstream white noise','#243449','dash')],'Frequency magnitude |f| (Hz)','Two-sided PSD (dB re 1 V²/Hz)',{log:true,yrange:[-175,-90],height:345}));
 $('dacReadout').textContent=!p.injection?'DAC injection is OFF: no correction is applied and the DAC noise contribution is excluded. Resolution settings are retained for when you turn injection back on.':m.q?`Effective step q = ${(m.q*1e6).toFixed(2)} µV per I/Q channel. Per-channel rounding bound q/2 = ${(m.q*5e5).toFixed(2)} µV; complex bound q/√2 = ${(m.q*1e6/Math.sqrt(2)).toFixed(2)} µV. Actual rounding error for this example: ${(Math.sqrt(residual)*1e6).toFixed(2)} µV. Isolation does not change q.`:'Ideal DAC selected: no rounding error. A nonzero leakage beat still leaves a time-varying residual.';
 const tq=dirichlet(m.ft,p.n), response=mag2(sub([1,0],mul(tq,windowFT(-m.ft,p.n,p.w))));
 $('targetReadout').textContent=`For the selected ${p.range.toFixed(2)} m target, fᵦ Tobs = ${(m.ft*p.n/FS).toFixed(3)}. A held, target-free calibration gives 0 dB target change. Same-record mean subtraction changes the transform at the true target frequency by ${db(response).toFixed(2)} dB. The continuous servo gives ${db(m.ft*m.ft/(m.ft*m.ft+p.servo*p.servo)).toFixed(2)} dB in steady state.`;
 jobs.push(combinedExperiment());
 jobs.push(paddingExperiment());
 jobs.push(adcExperiment(p,m));
 window.reportReady=Promise.all(jobs).then(()=>{$('plotStatus').textContent='Interactive plots ready · 10 charts';}); window.reportState={p,m};
}
const presets={dc:{delay:0,isolation:SIM.leakage_loss_db,bits:0,range:1,samples:1024,window:'hann',flicker:10000,servo:1000,extra:true,am:false,dacnoise:false},delay:{delay:0.1,isolation:SIM.leakage_loss_db,bits:14,range:1,samples:1024,window:'hann',flicker:10000,servo:1000,extra:true,am:false,dacnoise:false},floor:{delay:0,isolation:SIM.leakage_loss_db,bits:0,range:1,samples:1024,window:'hann',flicker:10000,servo:1000,extra:false,am:false,dacnoise:false}};
presets.simulator={...presets.dc,range:SIM.target_range_m,bits:14,extra:false,flicker:0};
presets.overload={...presets.simulator,isolation:15};
function preset(name){$('injection').checked=!['simulator','overload'].includes(name);for(const [id,v] of Object.entries(presets[name])){if(typeof v==='boolean')$(id).checked=v;else $(id).value=v;}render();}
if(typeof Plotly==='undefined'){$('failure').hidden=false;}else{
 document.querySelectorAll('input,select').forEach(e=>e.addEventListener('input',()=>{
  if(e.dataset.control){const source=$(e.dataset.control);if(e.type==='checkbox')source.checked=e.checked;else source.value=e.value;}
  render();
 }));
 document.querySelectorAll('[data-preset]').forEach(e=>e.addEventListener('click',()=>preset(e.dataset.preset)));
 render();
}
})();
