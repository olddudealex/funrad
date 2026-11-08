from pathlib import Path
import hashlib,json,subprocess
here=Path(__file__).resolve().parent
root=here.parents[1]
source=root/'Frontend/ti/fun_rad_pll.sim.txt'
data=[list(map(float,line.replace(',', '.').split())) for line in source.read_text().splitlines() if line.strip()]
assert len(data)==101 and all(data[i][0]<data[i+1][0] for i in range(len(data)-1))
html=(here/'report-source.html').read_text(encoding='utf-8')
controls=''
for key,label,lo,hi,step,value in [('delay','Leakage differential delay',0,1,.05,.1),('range','Selected target distance',.5,50,.5,2),('isolation','Extra isolation beyond 25 dB',0,40,1,0),('rcs','Target RCS',-40,10,1,0)]:
 controls+=f'<label>{label}<output id="{key}Value"></output><input id="{key}" type="range" min="{lo}" max="{hi}" step="{step}" value="{value}"></label>'
controls+='<label>Source relationship<select id="architecture"><option value="shared">Shared oscillator</option><option value="independent">Independent equal-noise sources</option></select></label>'
for marker,value in [('__CONTROLS__',controls),('__HASH__',hashlib.sha256(source.read_bytes()).hexdigest()),('__DATA__',json.dumps(data)),('__CODE__',(here/'report.js').read_text(encoding='utf-8')),('__PLOTLY__',(here.parent/'leakage/plotly-2.27.0.min.js').read_text(encoding='utf-8')),('__MATHJAX__',(here.parent/'leakage/tex-svg-3.2.2.js').read_text(encoding='utf-8'))]:
 html=html.replace(marker,value)
output=root/'Notes/FunRad/Reports/pll-phase-noise.interactive.htm'
output.write_text(html,encoding='utf-8')
subprocess.run(['node',str(here/'check.cjs')],check=True)
print(output)
