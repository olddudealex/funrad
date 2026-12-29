const $=id=>document.getElementById(id),C=299792458,FS=3500000,S=150e9;
const db=x=>x>0?10*Math.log10(x):null;
function L(f){if(f<100||f>1e8)return 0;let i=0;while(i<INPUT.length-2&&INPUT[i+1][0]<f)i++;const a=INPUT[i],b=INPUT[i+1],t=Math.log(f/a[0])/Math.log(b[0]/a[0]);return 10**((a[1]+t*(b[1]-a[1]))/10);}
function factor(f,tau,shared){return shared?4*Math.sin(Math.PI*f*tau)**2:2;}
const offsets=Array.from({length:1601},(_,i)=>100*10**(3*i/1600));
function integral(y){let v=0;for(let i=1;i<y.length;i++)v+=(y[i]+y[i-1])*(offsets[i]-offsets[i-1])/2;return v;}
function sinc(x){return Math.abs(x)<1e-10?1:Math.sin(Math.PI*x)/(Math.PI*x);}
function D(f,n){const a=Math.PI*f*(n-1)/FS,m=sinc(n*f/FS)/sinc(f/FS);return [m*Math.cos(a),m*Math.sin(a)];}
function W2(f,n,hann){const d=D(f,n);if(hann){const a=D(f+FS/n,n),b=D(f-FS/n,n);d[0]-=(a[0]+b[0])/2;d[1]-=(a[1]+b[1])/2;}return d[0]**2+d[1]**2;}
function trace(x,y,name,color){return {x,y,name,type:'scatter',mode:'lines',line:{color},connectgaps:false};}
let adcReference=null;
function plot(id,traces,xlabel,ylabel,log=false){if(adcReference&&$('adcShow').value==='on'){
 const {qpsd,qpower,at}=adcReference,x=traces[0].x;let y;
 if(id==='densityPlot')y=x.map(()=>$('densityScale').value==='linear'?qpsd:db(qpsd));
 if(id==='targetPlot')y=x.map(()=>$('targetScale').value==='linear'?qpower/(at*at):db(qpower/(at*at)));
 if(y)traces.push({...trace(x,y,'ADC quantization reference','#777777'),line:{color:'#777777',dash:'dot'}});
 }
 const host=$(id);let live=$(id+'-live');if(!live){live=document.createElement('div');live.id=id+'-live';host.appendChild(live);}return Plotly.react(live,traces,{height:410,margin:{t:65,l:90,r:30,b:65},legend:{orientation:'h',x:0,y:1.18,font:{size:11}},xaxis:{title:xlabel,type:log?'log':'linear'},yaxis:{title:ylabel},paper_bgcolor:'white',font:{color:'#243449'},uirevision:id+':'+ylabel},{responsive:true,displaylogo:false}).then(()=>host.classList.add('plot-ready'));}
function render(){
const shift=+$('shift').value,g=10**(shift/10),tau=+$('delay').value*1e-9,R=+$('range').value,tt=2*R/C,iso=+$('isolation').value,rcs=+$('rcs').value,shared=$('architecture').value==='shared',n=+$('samples').value,hann=$('window').value==='hann',a=SIM.leakage_v*10**(-(iso-SIM.leakage_loss_db)/20),fl=S*tau,linear=$('densityScale').value==='linear';
for(const [id,text] of Object.entries({shift:shift+' dB',delay:(tau*1e9).toFixed(2)+' ns',range:R.toFixed(1)+' m',isolation:iso+' dB',rcs:rcs+' dBsm'}))$(id+'Value').textContent=text;
const q=.0005,qpsd=q*q/(6*FS),qpower=qpsd*(hann?1.5:1)*FS/n,atRef=SIM.target_v*(45/R)**2*10**(rcs/20);
adcReference={qpsd,qpower,at:atRef};
const raw=offsets.map(f=>g*L(f)),lp=offsets.map((f,i)=>raw[i]*factor(f,tau,shared)),tp=offsets.map((f,i)=>raw[i]*factor(f,tt,shared));
const rms=Math.sqrt(2*integral(raw)),lrms=Math.sqrt(2*integral(lp)),trms=Math.sqrt(2*integral(tp));
$('sourceReadout').textContent=`100 Hz–100 kHz source phase RMS: ${(rms*180/Math.PI).toFixed(3)}°. This excludes unexported low offsets and all offsets above 100 kHz; it is not calibration phase drift.`;
$('delayReadout').textContent=`Leakage beat ${fl.toFixed(2)} Hz; target delay ${(tt*1e9).toFixed(2)} ns, beat ${(S*tt).toFixed(1)} Hz. Band-limited residual phase RMS: leakage ${(lrms*180/Math.PI).toExponential(3)}°, target ${(trms*180/Math.PI).toExponential(3)}°. ${shared&&tau===0?'Ideal shared-source leakage phase noise is exactly zero.':''}`;
const jobs=[];jobs.push(plot('sourcePlot',[trace(INPUT.map(x=>x[0]),INPUT.map(x=>x[1]+shift),'Exported SSB phase noise','#2863be')],'Offset frequency (Hz)','SSB phase noise (dBc/Hz)',true));
jobs.push(plot('correlationPlot',[trace(offsets,offsets.map(f=>db(factor(f,tau,shared))),'Leakage correlation factor','#007b70'),trace(offsets,offsets.map(f=>db(factor(f,tt,shared))),'Target correlation factor','#c42e62')],'Offset frequency (Hz)','PSD multiplier (dB)',true));
const ranges=Array.from({length:501},(_,i)=>i/10),at=SIM.target_v*(45/R)**2*10**(rcs/20);
function density(nu,beat,delay,amp){const f=Math.abs(nu-beat);if(f<100||f>1e5||Math.abs(nu)>1e5)return null;return amp*amp*g*L(f)*factor(f,delay,shared);}
const convert=x=>x===null?null:linear?x:db(x);
jobs.push(plot('densityPlot',[trace(ranges,ranges.map(r=>convert(density(2*S*r/C,fl,tau,a))),'Leakage PN only','#007b70'),trace(ranges,ranges.map(r=>convert(density(2*S*r/C,S*tt,tt,at))),'Selected target PN only','#c42e62')],'Apparent range (m)',linear?'Two-sided noise PSD (V²/Hz)':'Two-sided noise PSD (dB re 1 V²/Hz)'));
function noiseAt(r){const ft=2*S*r/C;return a*a*integral(offsets.map((f,i)=>lp[i]*((Math.abs(fl+f)<=1e5?W2(ft-fl-f,n,hann):0)+(Math.abs(fl-f)<=1e5?W2(ft-fl+f,n,hann):0))));}
const scan=Array.from({length:100},(_,i)=>(i+1)/2),powers=scan.map(noiseAt),margins=scan.map((r,i)=>db((SIM.target_v*(45/r)**2*10**(rcs/20))**2/powers[i])).map(x=>Number.isFinite(x)?x:null);
const power=noiseAt(R),margin=power?db(at*at/power):Infinity;
document.querySelectorAll('[data-mirror]').forEach(e=>{e.value=$(e.dataset.mirror).value;});document.querySelectorAll('[data-readout]').forEach(e=>{e.textContent=$(e.dataset.readout+'Value').textContent;});
const phaseVariance=trms*trms,delta=Array.from({length:401},(_,i)=>-5+i/40),ideal=delta.map(r=>W2(2*S*r/C,n,hann)),side=delta.map(r=>integral(offsets.map((f,i)=>tp[i]*(W2(2*S*r/C-f,n,hann)+W2(2*S*r/C+f,n,hann))))),total=ideal.map((x,i)=>(1-phaseVariance)*x+side[i]),lin=$('targetScale').value==='linear';
const convertPower=x=>lin?x:db(x);
jobs.push(plot('targetPlot',[trace(delta,ideal.map(convertPower),'Target without PN','#2863be'),trace(delta,total.map(convertPower),'Target with PN · mean power','#c42e62'),trace(delta,side.map(convertPower),'PN contribution only','#007b70')],'Range offset from true target (m)',lin?'Power / ideal target power':'Power / ideal target power (dB)'));
$('targetReadout').textContent=`Target phase RMS ${(trms*180/Math.PI).toExponential(3)}°; phase variance ${phaseVariance.toExponential(3)} rad². Approximate fraction of total power redistributed from coherent carrier: ${phaseVariance.toExponential(3)}. ${phaseVariance>.01?'Caution: small-phase approximation is becoming less accurate.':'Small-phase approximation applies to this modeled contribution.'}`;
const sumU2=n*(n*n-1)/(12*FS*FS),weights=Array.from({length:n},(_,i)=>(i-(n-1)/2)/FS/(2*Math.PI*sumU2));
const hf=offsets.map(f=>{const angle=-2*Math.PI*f/FS,cr=Math.cos(angle),ci=Math.sin(angle);let pr=1,pi=0,re=0,im=0;for(let i=0;i<n;i++){re+=weights[i]*pr;im+=weights[i]*pi;const next=pr*cr-pi*ci;pi=pr*ci+pi*cr;pr=next;}return re*re+im*im;});
function rangeSigma(r){return C/(2*S)*Math.sqrt(2*integral(offsets.map((f,i)=>raw[i]*factor(f,2*r/C,shared)*hf[i])));}
const sigmaR=rangeSigma(R),errors=scan.map(rangeSigma);jobs.push(plot('targetErrorPlot',[trace(scan,scan.map(()=>0),'No PN · ideal fit','#2863be'),trace(scan,errors.map(x=>x*1000),'With PN · phase-fit RMS error','#c42e62')],'True target range (m)','Band-limited range-error RMS (mm)'));
$('targetErrorReadout').textContent=`At ${R.toFixed(1)} m: modeled RMS range error ${(sigmaR*1e3).toExponential(3)} mm; equivalent beat-frequency RMS ${(sigmaR*2*S/C).toExponential(3)} Hz. Observation ${(n/FS*1e6).toFixed(2)} µs. This excludes all non-PLL error sources and phase noise outside 100 Hz–100 kHz.`;
$('sourcePlot-adc').textContent='These units are relative oscillator noise (dBc/Hz), not ADC volts. Use the voltage PSD and spectral-coefficient comparisons below.';
$('correlationPlot-adc').textContent='This is a dimensionless noise-power multiplier. ADC LSB has no direct meaning on this axis.';
$('targetPlot-adc').textContent=`ADC step: 500 µV per channel. Expected complex quantization RMS in one windowed coefficient: ${(Math.sqrt(qpower)*1e6).toFixed(3)} µV. Target PN-only coefficient RMS at its true frequency: ${(at*Math.sqrt(side[200])*1e6).toExponential(3)} µV. The dotted line uses that ADC coefficient power divided by target amplitude squared; it is not added to the modeled curves.`;
$('densityPlot-adc').textContent=`Illustrative complex two-sided ADC quantization PSD: ${db(qpsd).toFixed(2)} dB re 1 V²/Hz. It is shown on the same density axis as the phase-noise curves. One LSB itself is 0.5 mV, not a density.`;
$('targetErrorPlot-adc').textContent='An ADC LSB is not a distance increment. This plot remains the phase-noise-only uncertainty of the phase-slope fit. The ADC reference on the target spectrum shows signal-level relevance without inventing an LSB-to-distance conversion.';
window.pllState={rms,lrms,trms,power,margin,margins,sigmaR,ideal,side,total,errors};window.reportReady=Promise.all(jobs);return window.reportReady;
}
window.addEventListener('error',e=>{$('error').textContent=e.message;});window.addEventListener('unhandledrejection',e=>{$('error').textContent=String(e.reason);});const localSets={sourcePlot:['shift'],correlationPlot:['delay','range','architecture'],targetPlot:['range','rcs','shift','architecture','samples','window','targetScale','adcShow'],targetErrorPlot:['range','rcs','shift','architecture','samples'],densityPlot:['range','rcs','delay','isolation','shift','architecture','densityScale','adcShow']};
const labels={shift:'PLL noise shift',delay:'Leakage delay',range:'Target distance',rcs:'Target RCS',isolation:'TX–RX isolation',architecture:'Source relationship',samples:'Observation',window:'Spectrum window',targetScale:'Spectrum scale',densityScale:'Density scale',adcShow:'ADC comparison'};
for(const [plotId,keys] of Object.entries(localSets)){const host=$(plotId+'-controls');if(host.children.length)continue;for(const key of keys){const label=document.createElement('label');label.textContent=labels[key]+' ';if($(key+'Value')){const out=document.createElement('output');out.dataset.readout=key;label.appendChild(out);}const control=$(key).cloneNode(true);control.removeAttribute('id');control.dataset.mirror=key;label.appendChild(control);host.appendChild(label);}}
document.querySelectorAll('input,select').forEach(e=>e.addEventListener('input',()=>{if(e.dataset.mirror)$(e.dataset.mirror).value=e.value;render();}));render();
