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
function plot(id,traces,xlabel,ylabel,log=false){const host=$(id);let live=$(id+'-live');if(!live){live=document.createElement('div');live.id=id+'-live';host.appendChild(live);}return Plotly.react(live,traces,{height:410,margin:{t:65,l:90,r:30,b:65},legend:{orientation:'h'},xaxis:{title:xlabel,type:log?'log':'linear'},yaxis:{title:ylabel},paper_bgcolor:'white',font:{color:'#243449'},uirevision:id+':'+ylabel},{responsive:true,displaylogo:false}).then(()=>host.classList.add('plot-ready'));}
function render(){
const shift=+$('shift').value,g=10**(shift/10),tau=+$('delay').value*1e-9,R=+$('range').value,tt=2*R/C,iso=+$('isolation').value,rcs=+$('rcs').value,shared=$('architecture').value==='shared',n=+$('samples').value,hann=$('window').value==='hann',a=35.03361129760742*10**(-iso/20),fl=S*tau,linear=$('densityScale').value==='linear';
for(const [id,text] of Object.entries({shift:shift+' dB',delay:(tau*1e9).toFixed(2)+' ns',range:R.toFixed(1)+' m',isolation:iso+' dB',rcs:rcs+' dBsm'}))$(id+'Value').textContent=text;
const raw=offsets.map(f=>g*L(f)),lp=offsets.map((f,i)=>raw[i]*factor(f,tau,shared)),tp=offsets.map((f,i)=>raw[i]*factor(f,tt,shared));
const rms=Math.sqrt(2*integral(raw)),lrms=Math.sqrt(2*integral(lp)),trms=Math.sqrt(2*integral(tp));
$('sourceReadout').textContent=`100 Hz–100 kHz source phase RMS: ${(rms*180/Math.PI).toFixed(3)}°. This excludes unexported low offsets and all offsets above 100 kHz; it is not calibration phase drift.`;
$('delayReadout').textContent=`Leakage beat ${fl.toFixed(2)} Hz; target delay ${(tt*1e9).toFixed(2)} ns, beat ${(S*tt).toFixed(1)} Hz. Band-limited residual phase RMS: leakage ${(lrms*180/Math.PI).toExponential(3)}°, target ${(trms*180/Math.PI).toExponential(3)}°. ${shared&&tau===0?'Ideal shared-source leakage phase noise is exactly zero.':''}`;
const jobs=[];jobs.push(plot('sourcePlot',[trace(INPUT.map(x=>x[0]),INPUT.map(x=>x[1]+shift),'Exported SSB phase noise','#2863be')],'Offset frequency (Hz)','SSB phase noise (dBc/Hz)',true));
jobs.push(plot('correlationPlot',[trace(offsets,offsets.map(f=>db(factor(f,tau,shared))),'Leakage correlation factor','#007b70'),trace(offsets,offsets.map(f=>db(factor(f,tt,shared))),'Target correlation factor','#c42e62')],'Offset frequency (Hz)','PSD multiplier (dB)',true));
const ranges=Array.from({length:501},(_,i)=>i/10),at=.0003569749533198774*(45/R)**2*10**(rcs/20);
function density(nu,beat,delay,amp){const f=Math.abs(nu-beat);if(f<100||f>1e5||Math.abs(nu)>1e5)return null;return amp*amp*g*L(f)*factor(f,delay,shared);}
const convert=x=>x===null?null:linear?x:db(x);
jobs.push(plot('densityPlot',[trace(ranges,ranges.map(r=>convert(density(2*S*r/C,fl,tau,a))),'Leakage PN only','#007b70'),trace(ranges,ranges.map(r=>convert(density(2*S*r/C,S*tt,tt,at))),'Selected target PN only','#c42e62')],'Apparent range (m)',linear?'Two-sided noise PSD (V²/Hz)':'Two-sided noise PSD (dB re 1 V²/Hz)'));
function noiseAt(r){const ft=2*S*r/C;return a*a*integral(offsets.map((f,i)=>lp[i]*((Math.abs(fl+f)<=1e5?W2(ft-fl-f,n,hann):0)+(Math.abs(fl-f)<=1e5?W2(ft-fl+f,n,hann):0))));}
const scan=Array.from({length:100},(_,i)=>(i+1)/2),powers=scan.map(noiseAt),margins=scan.map((r,i)=>db((.0003569749533198774*(45/r)**2*10**(rcs/20))**2/powers[i])).map(x=>Number.isFinite(x)?x:null);
jobs.push(plot('marginPlot',[trace(scan,margins,'Target / modeled leakage PN in coefficient','#2863be')],'True target range (m)','PN-only power margin (dB)'));
const power=noiseAt(R),margin=power?db(at*at/power):Infinity;
$('marginReadout').textContent=`At ${R.toFixed(1)} m: target amplitude ${(at*1000).toFixed(3)} mV; known-band leakage PN coefficient RMS ${(Math.sqrt(power)*1e6).toExponential(3)} µV; PN-only margin ${Number.isFinite(margin)?margin.toFixed(1)+' dB':'infinite (zero modeled contribution)'}. ENBW ${((hann?1.5:1)*FS/n).toFixed(1)} Hz. Omitted noise can only worsen a leakage-only margin; shared target/leakage cross terms are not modeled here.`;
window.pllState={rms,lrms,trms,power,margin,margins};window.reportReady=Promise.all(jobs);return window.reportReady;
}
window.addEventListener('error',e=>{$('error').textContent=e.message;});window.addEventListener('unhandledrejection',e=>{$('error').textContent=String(e.reason);});document.querySelectorAll('input,select').forEach(e=>e.addEventListener('input',render));render();
