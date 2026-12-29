/* Offline DOM integration test: actual Plotly/MathJax, no browser navigation or network. */
const fs=require('fs'),path=require('path'),assert=require('assert');
const {JSDOM,VirtualConsole}=require('jsdom');
const errors=[];
const vc=new VirtualConsole();vc.on('jsdomError',e=>errors.push(e));vc.on('error',e=>errors.push(e));
const file=path.join(__dirname,'../../Notes/FunRad/Reports/pll-phase-noise.interactive.htm');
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
 const w=dom.window,d=w.document;await w.MathJax.startup.promise;await w.reportReady;
 assert.equal(d.querySelectorAll('.plot-ready').length,5);assert.equal(d.querySelectorAll('mjx-merror,[data-mjx-error]').length,0);assert.equal(d.querySelectorAll('.equation mjx-container').length,13);assert.equal(errors.length,0);
 assert.equal(d.querySelectorAll('.local-controls').length,5);assert.equal(d.getElementById('densityPlot-live').data.length,3);
 const baseline={...w.pllState};assert(baseline.power>0);assert(baseline.lrms<baseline.trms);assert(baseline.sigmaR>0);assert(baseline.total.every(x=>x>=0));
 for(const host of d.querySelectorAll('div.plot')){const live=d.getElementById(host.id+'-live');const url=await w.Plotly.toImage(live,{format:'svg',width:1100,height:410});const svg=decodeURIComponent(url.slice(url.indexOf(',')+1));fs.writeFileSync(path.join(__dirname,host.id+'-preview.svg'),svg);const img=d.createElement('img');img.className='plot-preview';img.alt='Initial settings: '+host.id;img.src='data:image/svg+xml;base64,'+Buffer.from(svg).toString('base64');host.prepend(img);}
 async function set(id,value){d.getElementById(id).value=value;d.getElementById(id).dispatchEvent(new w.Event('input'));await w.reportReady;}
 await set('delay','0');assert.equal(w.pllState.power,0);assert.equal(w.pllState.lrms,0);assert(Math.abs(w.pllState.sigmaR/baseline.sigmaR-1)<1e-10);
 await set('architecture','independent');assert(w.pllState.power>baseline.power);assert(Math.abs(w.pllState.lrms/w.pllState.rms-Math.sqrt(2))<1e-10);
 await set('architecture','shared');await set('delay','0.1');await set('isolation','55');assert(Math.abs(w.pllState.power/baseline.power-.01)<1e-10);
 await set('isolation','35');await set('shift','10');assert(Math.abs(w.pllState.power/baseline.power-10)<1e-9);assert(Math.abs(w.pllState.sigmaR/baseline.sigmaR-Math.sqrt(10))<1e-9);
 await set('shift','0');await set('rcs','-20');assert(Math.abs(w.pllState.margin-baseline.margin+20)<1e-8);assert(Math.abs(w.pllState.sigmaR/baseline.sigmaR-1)<1e-10);
 await set('rcs','0');await set('samples','1024');await set('window','rect');assert(w.pllState.power>0);await set('densityScale','linear');assert(d.getElementById('densityPlot-live').data[0].y.every(v=>v===null||v>=0));
 await set('samples','3500');await set('window','hann');await set('densityScale','db');
 for(const host of d.querySelectorAll('div.plot')){d.getElementById(host.id+'-live').remove();host.classList.remove('plot-ready');}
 fs.writeFileSync(file,dom.serialize());console.log('PASS: five offline Plotly charts, thirteen LaTeX derivations, zero-delay cancellation, independent-source factor, isolation/RCS/PSD scaling, controls. Baseline:',baseline);dom.window.close();
}finish().catch(e=>{console.error(e);dom.window.close();process.exitCode=1;});
