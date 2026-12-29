/* Offline DOM integration test: actual Plotly/MathJax, no browser navigation or network. */
const fs=require('fs'),path=require('path'),assert=require('assert');
const {JSDOM,VirtualConsole}=require('jsdom');
const errors=[];
const vc=new VirtualConsole();vc.on('jsdomError',e=>errors.push(e));vc.on('error',e=>errors.push(e));
const file=path.join(__dirname,'../TX-RX Leakage Explained.html');
const dom=new JSDOM(fs.readFileSync(file,'utf8'),{
 runScripts:'dangerously',pretendToBeVisual:true,virtualConsole:vc,
 // No resources loader: the test cannot make network requests.
 beforeParse(w){
  w.TextDecoder=TextDecoder;w.TextEncoder=TextEncoder;w.URL.createObjectURL=()=> 'blob:disabled-test';
  Object.defineProperty(w,'localStorage',{value:{getItem:()=>null,setItem(){},removeItem(){}}});
  w.HTMLCanvasElement.prototype.getContext=()=>({measureText:s=>({width:String(s).length*7}),createLinearGradient:()=>({addColorStop(){}}),fillRect(){},getImageData:()=>({data:new Uint8ClampedArray(4)})});
  w.SVGElement.prototype.getBBox=function(){let size=parseFloat(this.style.fontSize)||12;return {x:0,y:-size*.8,width:(this.textContent||'').length*size*.56,height:size*1.2};};
  w.SVGElement.prototype.getComputedTextLength=function(){return this.getBBox().width};
  w.SVGElement.prototype.getBoundingClientRect=function(){const b=this.getBBox();return {...b,left:b.x,top:b.y,right:b.x+b.width,bottom:b.y+b.height};};
 }
});
async function finish(){
 const w=dom.window,d=w.document;
 await w.MathJax.startup.promise;await w.reportReady;
 assert.equal(d.querySelectorAll('.plot-ready').length,10);
 assert.equal(d.querySelectorAll('.equation mjx-container[jax="SVG"]').length,16);
 assert.equal(d.querySelectorAll('[data-mjx-error],mjx-merror').length,0);
 assert.equal(d.getElementById('failure').hidden,true);
 // Saved isolation: no overload, with or without the correction.
 assert.equal(w.adcState.beforeClips,0);assert.equal(w.adcState.afterClips,0);
 assert(Math.abs(w.reportState.m.a[0]-w.simulatorSnapshot.leakage_v)<1e-9);
 assert(Math.abs(w.adcState.digitized[0]-w.simulatorSnapshot.leakage_v)<.002);
 // Poor isolation must reproduce the ADC overload; +20 dB isolation is 10 times less voltage.
 d.querySelector('[data-preset="overload"]').click();await w.reportReady;
 assert.equal(w.adcState.beforeClips,w.reportState.p.n);assert(Math.abs(w.adcState.digitized[0]-4.0955)<1e-9);
 assert(Math.abs(w.reportState.m.a[0]/w.simulatorSnapshot.leakage_v-10)<1e-9);
 // A quantized DAC cannot correct beyond its span.
 d.getElementById('injection').click();await w.reportReady;assert(w.reportState.m.correction[0]<5);assert.equal(w.adcState.afterClips,0);
 d.querySelector('[data-preset="dc"]').click();await w.reportReady;assert.equal(w.reportState.p.iso,w.simulatorSnapshot.leakage_loss_db);
 // The OFF state must restore the uncancelled waveform and exclude DAC noise.
 d.getElementById('dacnoise').click();await w.reportReady;
 d.getElementById('injection').click();await w.reportReady;
 assert.equal(w.reportState.p.injection,false);
 assert.equal(w.reportState.m.correction[0],0);assert.equal(w.reportState.m.correction[1],0);
 assert.equal(d.getElementById('bits').disabled,true);
 const offTone=d.getElementById('tonePlot-live').data;
 assert.deepEqual(offTone[0].y,offTone[1].y);
 const offNoise=d.getElementById('noiseAfterPlot-live').data;
 assert.deepEqual(offNoise[0].y,offNoise[1].y);
 d.getElementById('injection').click();await w.reportReady;
 assert.equal(w.reportState.p.injection,true);assert.equal(d.getElementById('bits').disabled,false);
 assert(d.getElementById('noiseAfterPlot-live').data[1].y[0]>d.getElementById('noiseAfterPlot-live').data[0].y[0]);
 d.getElementById('dacnoise').click();await w.reportReady;
 for(const e of d.querySelectorAll('.plot-live')){
  assert(e.querySelectorAll('.scatterlayer .trace').length>0,e.id);
  assert(e.querySelectorAll('path.js-line').length>0,e.id);
 }
 if(process.argv.includes('--previews')){
  for(const host of d.querySelectorAll('div.plot')){
   const live=d.getElementById(host.id+'-live');
   const svgURL=await w.Plotly.toImage(live,{format:'svg',width:1050,height:live.layout.height});
   const svg=decodeURIComponent(svgURL.slice(svgURL.indexOf(',')+1));assert(svg.includes('<svg'));
   fs.writeFileSync(path.join(__dirname,host.id+'-preview.svg'),svg);
   const img=d.createElement('img');img.className='plot-preview';img.alt='Initial settings: '+host.id.replace('Plot','')+' chart. Interactive chart loads when JavaScript is enabled.';
   img.src='data:image/svg+xml;base64,'+Buffer.from(svg).toString('base64');
   const label=d.createElement('p');label.className='preview-label';label.textContent='Static preview · initial settings';host.prepend(img,label);
  }
 }
 d.querySelector('[data-preset="delay"]').click();await w.reportReady;assert(Math.abs(w.reportState.p.tau-0.1e-9)<1e-20);
 for(const [id,val] of [['samples','3500'],['window','rect'],['bits','18'],['delay','1'],['isolation','40'],['range','15'],['servo','10000'],['flicker','0']]){
  d.getElementById(id).value=val;d.getElementById(id).dispatchEvent(new w.Event('input',{bubbles:true}));await w.reportReady;
 }
 for(const id of ['extra','am','dacnoise']){d.getElementById(id).click();await w.reportReady;}
 assert.equal(d.querySelectorAll('.plot-ready').length,10);assert.equal(w.reportState.p.n,3500);assert.equal(w.reportState.p.w,'rect');
 assert.equal(d.querySelectorAll('.plot-controls').length,8);
 const localDelay=d.getElementById('tonePlot-delay');localDelay.value='0.15';localDelay.dispatchEvent(new w.Event('input',{bubbles:true}));await w.reportReady;
 assert.equal(d.getElementById('delay').value,'0.15');assert.equal(d.getElementById('timePlot-delay').value,'0.15');
 d.getElementById('noiseAfterPlot-injection').click();await w.reportReady;
 assert.equal(d.getElementById('injection').checked,false);assert.equal(d.getElementById('tonePlot-injection').checked,false);assert.equal(d.getElementById('tonePlot-bits').disabled,true);
 assert.equal(d.getElementById('failure').hidden,true);assert.equal(errors.length,0,errors.map(e=>e.stack||String(e)).join('\n'));
 // Isolated target estimates must obey the half-grid rounding bound for every acquisition/padding choice.
 for(const n of ['100','292.5714285714','1000'])for(const pad of ['1','2','8','16','64']){
  d.getElementById('padObs').value=n;d.getElementById('padFactor').value=pad;
  d.getElementById('padFactor').dispatchEvent(new w.Event('input'));await w.reportReady;
  const state=w.paddingState;
  [.5,.7].forEach((r,i)=>assert(Math.abs(state.estimates[i]-r)<=state.step/2+1e-12));
 }
 d.getElementById('padLeak').value='1';d.getElementById('padLeak').dispatchEvent(new w.Event('input'));await w.reportReady;
 assert.equal(w.paddingState.leak,1);assert(d.getElementById('paddingReadout').textContent.includes('NOT a bound'));
 d.getElementById('padObs').value='1000';d.getElementById('padFactor').value='16';d.getElementById('padLeak').value='0';
 d.getElementById('padFactor').dispatchEvent(new w.Event('input'));await w.reportReady;
 const baseStep=w.paddingState.step;
 for(const rate of ['100000','1000000','7000000']){
  d.getElementById('padRate').value=rate;d.getElementById('padRate').dispatchEvent(new w.Event('input'));await w.reportReady;
  assert(Math.abs(w.paddingState.step/baseStep-1)<1e-12);assert.equal(w.paddingState.n,Number(rate)/1000);
 }
 d.getElementById('padRate').value='3500000';d.getElementById('padRate').dispatchEvent(new w.Event('input'));await w.reportReady;
 // Verify scale changes convert units, rather than logarithmically scaling dB values.
 for(const id of ['tonePlot','noisePlot','noiseAfterPlot','processingPlot','servoPlot']){
  const before=Array.from(d.getElementById(id+'-live').data[0].y);
  const control=d.getElementById(id+'-yscale');control.value='linear';control.dispatchEvent(new w.Event('input'));await w.reportReady;
  const after=d.getElementById(id+'-live').data[0].y;
  const factor=['tonePlot','processingPlot'].includes(id)?20:10;
  before.forEach((v,i)=>{if(v!==null&&v>-240)assert(Math.abs(after[i]/(10**(v/factor))-1)<1e-12);});
  assert.equal(d.getElementById(id+'-live').layout.yaxis.autorange,true);
  control.value='db';control.dispatchEvent(new w.Event('input'));await w.reportReady;
 }
 for(const id of ['noisePlot','servoPlot']){
  const control=d.getElementById(id+'-xscale');control.value='linear';control.dispatchEvent(new w.Event('input'));await w.reportReady;
  assert.equal(d.getElementById(id+'-live').layout.xaxis.type,'linear');
  control.value='log';control.dispatchEvent(new w.Event('input'));await w.reportReady;
  assert.equal(d.getElementById(id+'-live').layout.xaxis.type,'log');
 }
 assert.equal(w.rangeSweepState.length,50);
 assert(w.rangeSweepState.every(r=>r.peaks.every(Number.isFinite)));
 const selected=w.rangeSweepState.find(r=>r.range===w.combinedState.range);assert.deepEqual(selected.peaks,w.combinedState.peaks);
 const targetPower=w.reportState.m.at.reduce((a,v)=>a+v*v,0);
 d.getElementById('tonePlot-rcs').value='-20';d.getElementById('tonePlot-rcs').dispatchEvent(new w.Event('input'));await w.reportReady;
 assert.equal(d.getElementById('combinedPlot-rcs').value,'-20');assert.equal(d.getElementById('rangeErrorPlot-rcs').value,'-20');
 assert(Math.abs(w.reportState.m.at.reduce((a,v)=>a+v*v,0)/targetPower-.01)<1e-10);
 d.getElementById('rcs').value='0';d.getElementById('rcs').dispatchEvent(new w.Event('input'));await w.reportReady;
 const levels=d.getElementById('combinedPlot-live').data[0].y.slice();
 d.getElementById('combinedPlot-yscale').value='linear';d.getElementById('combinedPlot-yscale').dispatchEvent(new w.Event('input'));await w.reportReady;
 d.getElementById('combinedPlot-live').data[0].y.forEach((v,i)=>{if(levels[i]>-240)assert(Math.abs(v/10**(levels[i]/20)-1)<1e-10);});
 assert(d.getElementById('cxRangeValue').textContent.includes('m'));
 assert.equal(w.combinedState.clips,0);
 assert(Math.abs(w.combinedState.peaks[1]-w.combinedState.range)<0.02);
 for(const [id,value] of [['cxAmp','5'],['cxPhase','5'],['cxNoise','0.01']]){
 d.getElementById(id).value=value;d.getElementById(id).dispatchEvent(new w.Event('input'));await w.reportReady;
 assert(w.combinedState.peaks.every(Number.isFinite));
 }
 d.getElementById('cxDac').value='0';d.getElementById('cxIso').value='15';d.getElementById('cxIso').dispatchEvent(new w.Event('input'));await w.reportReady;
 assert(w.combinedState.clips>0);assert(w.combinedState.calClips>0);
 for(const [id,value] of [['cxAmp','0'],['cxPhase','0'],['cxNoise','0'],['cxDac','1'],['cxIso','35'],['combinedPlot-yscale','db']])d.getElementById(id).value=value;
 d.getElementById('cxIso').dispatchEvent(new w.Event('input'));await w.reportReady;
 if(process.argv.includes('--previews')){
  d.querySelector('[data-preset="dc"]').click();await w.reportReady;
  for(const host of d.querySelectorAll('div.plot')){d.getElementById(host.id+'-live').remove();host.classList.remove('plot-ready');}
  d.getElementById('plotStatus').textContent='Loading interactive plots… Static previews show the initial settings until the interactive charts are ready.';
  fs.writeFileSync(file,dom.serialize());
 }
 console.log('PASS: Plotly '+w.Plotly.version+' creates 10 SVG charts; MathJax renders 16 LaTeX blocks; controls update; zero runtime errors. Network loading disabled.');
 dom.window.close();
}
finish().catch(e=>{console.error(e);dom.window.close();process.exitCode=1});
