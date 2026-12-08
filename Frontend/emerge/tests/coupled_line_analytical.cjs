/* Validate the exact model embedded in the standalone HTML. No dependencies.
 * Run from repository root: node Frontend/emerge/tests/coupled_line_analytical.cjs
 */
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const file=path.resolve(__dirname,'../../../Notes/FunRad/Frontend/Coupler/coupled-line-length-explorer.html');
const html=fs.readFileSync(file,'utf8');
const source=html.match(/<script id="analytical-model">([\s\S]*?)<\/script>/)[1];
const context={Math};vm.createContext(context);vm.runInContext(source,context);
const M=context.CoupledLineModel;
const p={length:7.14,freq:5.8,ee:3.549,eo:3.029,ze:59.85,zo:2500/59.85};
const close=(a,b,tol=2e-12)=>assert.ok(Math.abs(a-b)<tol,`${a} != ${b}`);
const zero=a=>close(M.mag(a),0);
let maxEnergyError=0,maxUnitaryError=0;
for(let n=0;n<501;n++){
  const q={...p,length:n*.8,freq:1+(n%91)*.1,ze:27+(n%70),zo:29+(n%59),ee:1+(n%51)*.09,eo:1.1+(n%47)*.09};
  const a=M.response(q).S,sum=a.reduce((s,v)=>s+M.abs2(v),0);
  maxEnergyError=Math.max(maxEnergyError,Math.abs(sum-1));close(sum,1);
  const [r,t,c,d]=a,S=[[r,t,c,d],[t,r,d,c],[c,d,r,t],[d,c,t,r]];
  for(let i=0;i<4;i++)for(let j=0;j<4;j++){
    let re=0,im=0;
    for(let k=0;k<4;k++){re+=S[k][i][0]*S[k][j][0]+S[k][i][1]*S[k][j][1];im+=S[k][i][0]*S[k][j][1]-S[k][i][1]*S[k][j][0];}
    maxUnitaryError=Math.max(maxUnitaryError,Math.abs(re-(i===j?1:0)),Math.abs(im));close(re,i===j?1:0);close(im,0);
  }
  const equal=M.response({...q,eo:q.ee,zo:2500/q.ze}).S;
  zero(equal[0]);zero(equal[3]);
}
const start=M.response({...p,length:0}).S;zero(start[0]);zero(start[2]);zero(start[3]);close(start[1][0],1);
const matched={...p,ze:50,zo:50};
for(let length=0;length<400;length+=1.7){
  const a=M.response(matched,length),delta=(a.e.theta-a.o.theta)/2;
  zero(a.S[0]);zero(a.S[2]);close(M.abs2(a.S[1]),Math.cos(delta)**2);close(M.abs2(a.S[3]),Math.sin(delta)**2);
}
const beat=M.response(matched,M.lengths(matched).beat).S;zero(beat[1]);close(M.abs2(beat[3]),1);
const lengths=M.lengths(p),quarter=M.response(p,lengths.quarter).S,half=M.response(p,lengths.half).S;
assert.ok(M.mag(quarter[2])>M.mag(quarter[3]));assert.ok(M.mag(half[3])>M.mag(half[2]));
assert.ok(M.consistency(p).passed,'Default modal set must pass necessary checks');
const screenshot=M.consistency({...p,ze:50.11,zo:2500/50.11});
assert.equal(screenshot.passed,false);assert.equal(screenshot.capacitanceOK,false);assert.equal(screenshot.inductanceOK,true);
close(screenshot.requiredRatio,1.0824388295615088);close(screenshot.minLockedZe,52.02016026411081);
assert.ok(!M.consistency({...p,ze:50,zo:50}).passed,'Unequal velocities with equal impedances must fail');
assert.ok(M.consistency({...p,ze:50,zo:50,eo:p.ee}).passed,'Identical uncoupled modes are consistent');
const reverse=M.consistency({...p,ze:50,zo:50,ee:3,eo:3.5});
assert.equal(reverse.capacitanceOK,true);assert.equal(reverse.inductanceOK,false);
console.log('PASS: necessary modal-capacitance/inductance checks, screenshot case, equal-mode limit and reversed velocity ordering.');
console.log('PASS: 501 lossless/unitary cases; equal-speed isolation; zero length; exact matched-mode beating; port-dominance reversal.');
console.log(JSON.stringify({maxEnergyError,maxUnitaryError,quarter:{length_mm:lengths.quarter,S31_dB:M.db(quarter[2]),S41_dB:M.db(quarter[3])},half:{length_mm:lengths.half,S31_dB:M.db(half[2]),S41_dB:M.db(half[3])},beat_mm:lengths.beat},null,2));
// Parse the complete UI script too, independently of any browser globals.
for(const match of html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g))new vm.Script(match[1]);
