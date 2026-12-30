"""Build the Power Detector sheet through Konnect (KiCad closed):  python power_detector.py PROJECT_FOLDER
Half-wave coupler, one AD8318 for forward and one for reflected power, connected as in the datasheet (Figure 23).
Changes for 5.8 GHz: a line with two open stubs matches the input (Frontend/emerge/detector_match), 3.3 pF blocks DC, 1 kohm at TADJ, 10 dB resistor attenuator at each input.
KICAD10_3RD_PARTY must point to a copy of the JLCPCB library converted by `kicad-cli sym upgrade` (else pins get tildes)."""
import os, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]/'FrontendPCBCouponRevC_scripts'))
os.environ.setdefault('KICAD10_3RD_PARTY', str(Path.home()/'Documents/KiCad/10.0/3rdparty'))
from konnect_client import K

root = Path(sys.argv[1]); SCH = str(root/'power_detector.kicad_sch'); TOP = str(root/'Frontend.kicad_sch')
k = K('sch_components', 'sch_wiring', 'sch_batch', 'sch_hierarchy', 'sch_analysis', 'library')
R, C = 'PCM_JLCPCB-Resistors:0402,', 'PCM_JLCPCB-Capacitors:0402,'
have = {c['reference'] for c in k.call('list_schematic_components', schematic=SCH)['components']}
assert have == {'U5', 'U6', 'PD2', 'SH1'}, have
used = {r for p in root.glob('*.kicad_sch') for r in re.findall(r'"Reference" "([RC]\d+)"', p.read_text(encoding='utf-8'))}
nr, nc = (max(int(r[1:]) for r in used if r[0] == t)+1 for t in 'RC'); print('first new parts', nr, nc)

k.call('batch_delete_schematic_components', schematic=SCH, references=['SH1', 'PD2'])       # shield can; old comb coupler
X, Y1, Y2 = 177.8, 71.12, 127.0                 # left pins of the detectors, input line of each
parts, wires, power, labels, field, nocon = [dict(reference='PD2', lib_id='Frontend:DirCoupler_HalfWave', x=114.3, y=68.58, rotation=0, footprint='Frontend:FunRad_Coupler_5GHz8_HalfWave_L13.6')], [], [], [], {}, []
def wire(*p):
    for a, b in zip(p, p[1:]): wires.append(dict(x1=round(a[0], 2), y1=round(a[1], 2), x2=round(b[0], 2), y2=round(b[1], 2)))
def res(v, x, y, rot, side='right'):
    global nr; r = f'R{nr}'; nr += 1; parts.append(dict(reference=r, lib_id=f'{R}{v}Ω', x=x, y=y, rotation=rot)); w = .64*(len(v)+1)
    if rot: field[r] = dict(Reference=dict(x=x-1.2, y=y-2.1, rotation=90), Value=dict(x=x+2.7, y=y-2.1, rotation=90))
    elif side == 'left': field[r] = dict(Reference=dict(x=x-1.778-2*w, y=y-1, rotation=0), Value=dict(x=x-1.778-w, y=y+1, rotation=0))
    else: field[r] = dict(Reference=dict(x=x+1.778, y=y-1, rotation=0), Value=dict(x=x+1.778+w, y=y+1, rotation=0))
def cap(v, x, y, rot, dy=-2.79):
    global nc; r = f'C{nc}'; nc += 1; parts.append(dict(reference=r, lib_id=C+v, x=x, y=y, rotation=rot))
    if rot: field[r] = dict(Reference=dict(x=x-3.3, y=y+dy, rotation=90), Value=dict(x=x+3.3, y=y+dy, rotation=90))
def gnd(x, y): power.append(('GND', x, y))

for u, y, out in (('U6', Y1, 'DET_FWD'), ('U5', Y2, 'DET_REV')):
    k.call('move_schematic_component', schematic=SCH, reference=u, x=X+11.43, y=y+12.7)
    # 10 dB attenuator, DC block, then the match made of lines
    res('100', 129.54, y+3.81, 0); res('75', 134.62, y, 90); res('100', 139.7, y+3.81, 0); gnd(129.54, y+7.62); gnd(139.7, y+7.62)
    wire((127, y), (130.81, y)); wire((138.43, y), (146.05, y)); cap('3.3pF', 149.86, y, 90); wire((153.67, y), (160.02, y)); tl = 'TL1' if u == 'U6' else 'TL2'
    parts.append(dict(reference=tl, lib_id='Frontend:LineMatch_AD8318_5GHz8', x=163.83, y=y, rotation=0)); field[tl] = dict(Reference=dict(x=163.83, y=y-5.2, rotation=0), Value=dict(x=163.83, y=y-3.3, rotation=0)); wire((167.64, y), (X, y))
    wire((X, y+2.54), (176.53, y+2.54)); cap('1nF', 172.72, y+2.54, 90, 2.9); wire((168.91, y+2.54), (160.02, y+2.54)); gnd(160.02, y+2.54)
    wire((X, y+7.62), (167.64, y+7.62)); power.append(('+5V', 167.64, y+7.62, 90))                             # enable: always on
    wire((X, y+12.7), (152.4, y+12.7)); cap('220pF', 152.4, y+16.51, 0); gnd(152.4, y+20.32)            # output filter
    wire((X, y+15.24), (171.45, y+15.24)); res('1k', 171.45, y+19.05, 0, 'left'); gnd(171.45, y+22.86)     # temperature compensation
    for d in (20.32, 22.86, 25.4): wire((X, y+d), (175.26, y+d))
    wire((175.26, y+20.32), (175.26, y+30.48), (127, y+30.48)); power.append(('+5V', 127, y+30.48))
    for x, v in ((132.08, '100nF'), (143.51, '100pF'), (154.94, '100nF'), (166.37, '100pF')): cap(v, x, y+34.29, 0); gnd(x, y+38.1)
    x = X+22.86; wire((x, y), (213.36, y)); wire((x, y+2.54), (205.74, y+2.54), (205.74, y)); labels.append((out, 213.36, y, 0, 'output'))   # VSET to VOUT
    nocon.append((x, y+7.62))
    for i in range(6): wire((x, y+12.7+2.54*i), (203.2, y+12.7+2.54*i))
    wire((203.2, y+12.7), (203.2, y+27.94)); gnd(203.2, y+27.94)
wire((101.6, 71.12), (96.52, 71.12), (96.52, Y2), (127, Y2))
wire((101.6, 66.04), (91.44, 66.04)); labels.append(('PA_OUT', 91.44, 66.04, 180, 'input'))
wire((127, 66.04), (137.16, 66.04)); labels.append(('TX_ANT', 137.16, 66.04, 0, 'output'))

done = k.call('batch_place_components', schematic=SCH, components=parts); assert not done.get('errors'), done['errors']
pins = {(r, p['number']): (round(p['x'], 2), round(p['y'], 2)) for r in ('U5', 'U6', 'PD2') for p in k.call('get_schematic_pin_locations', schematic=SCH, reference=r)['pins']}
want = {('U6', '14'): (X, Y1), ('U6', '9'): (X, Y1+25.4), ('U6', '6'): (X+22.86, Y1), ('U5', '14'): (X, Y2), ('U5', '8'): (X+22.86, Y2+25.4), ('PD2', '1'): (101.6, 66.04), ('PD2', '2'): (127, 66.04), ('PD2', '3'): (101.6, 71.12), ('PD2', '4'): (127, 71.12)}
assert all(pins.get(n) == (round(v[0], 2), round(v[1], 2)) for n, v in want.items()), pins
k.call('batch_add_wire', schematic=SCH, wires=wires)
for x, y in nocon: k.call('add_no_connect', schematic=SCH, x=x, y=y)
num = lambda p: {int(n) for n in re.findall(r'"Reference" "#PWR0*(\d+)"', Path(p).read_text(encoding='utf-8'))}
last = max(n for p in root.glob('*.kicad_sch') for n in num(p))                             # numbers must be unique in the project
for n, x, y, *a in power: k.call('add_power_symbol', schematic=SCH, power_net=n, x=x, y=y, rotation=a[0] if a else 0)
mine = sorted(num(SCH), reverse=True); assert len(mine) == len(power), (mine, len(power))
for i, n in enumerate(mine): k.call('edit_schematic_component', schematic=SCH, reference=f'#PWR0{n}', new_reference=f'#PWR0{last+1+i}')
for n, x, y, rot, shape in labels: k.call('add_schematic_net_label', schematic=SCH, net=n, x=x, y=y, rotation=rot, label_type='hierarchical_label', shape=shape)
k.call('edit_schematic_component', schematic=SCH, reference='PD2', value='Dir Coupler 20 dB')
for r, p in field.items(): k.call('edit_schematic_component', schematic=SCH, reference=r, field_placements=p)
for t, x, y in (
 ('COUPLER, half a wavelength at 5.8 GHz (simulated)\nCoupling -20 dB, loss 0.9 dB.\nPin 4, far end: forward power, to U6.\nPin 3, beside the input: reflected power, to U5.', 25.4, 78.74),
 ('INPUT MATCH at 5.8 GHz\nThe AD8318 input is 22 - j16 ohm: only 7 dB return loss.\nTL1 / TL2 bring it to 50 ohm: 3.9 mm of line and two\nopen stubs of 1.9 mm, simulated in EMerge.\nPut the start of TL on the centre of pin 14.\nC30 / C37 only block DC: 3.3 pF is nearly a short here.\nPlace them 0.3 mm behind the stubs.\nNo 52.3 ohm as in the datasheet: worse at 5.8 GHz.', 25.4, 90.17),
 ('INPUT ATTENUATORS, 10 dB\nThey cover the tolerance of the chip input:\nabout 29 dB return loss at the coupler, 27 dB at worst.\nA bad match at U6 sends part of its signal\nback through the coupler into U5.', 25.4, 107.95),
 ('LEVELS at the match input of U6 = PA_OUT - 30 dB\nMaximum TX power: -21 dBm.\nFar target: -29 dBm. Close target: -46 dBm.\nRange with this match: about -61 ... -4 dBm.\nMeasure the antenna match at a high TX setting:\nat the close-target setting U5 gets too little power.', 25.4, 121.92),
 ('OUTPUTS\nVoltage = about 0.0243 V x (21.6 - P in dBm).\nMore power gives less voltage:\n-21 dBm: 1.0 V. -46 dBm: 1.6 V.\nNo signal: about 2.1 V.\nCalibrate on the finished board.\nThe ADC input must accept 0 ... 2.2 V.', 25.4, 137.16),
 ('SUPPLY 5 V, typically 68 mA for each detector.\nOne 100 pF at pins 3 and 4, one at pin 9,\neach with its 100 nF.', 25.4, 154.94)):
    k.call('add_schematic_text', schematic=SCH, text=t, x=x, y=y, size=1.27, justify='left top')
# top page
B = 'Power Detector'
for n, y, side, io in (('PA_OUT', 66.04, 'left', 'input'), ('TX_ANT', 66.04, 'right', 'output'), ('DET_FWD', 69.85, 'right', 'output'), ('DET_REV', 72.39, 'right', 'output')):
    k.call('add_sheet_pin', schematic=TOP, sheet_name=B, pin_name=n, pin_type=io, side=side, x=186.69 if side == 'left' else 214.63, y=y)
j = {p['number']: (round(p['x'], 2), round(p['y'], 2)) for p in k.call('get_schematic_pin_locations', schematic=TOP, reference='J6')['pins']}; print('J6', j)
a = j['1']; w = [((171.45, 36.83), (179.07, 36.83)), ((179.07, 36.83), (179.07, 66.04)), ((179.07, 66.04), (186.69, 66.04))]
assert a[1] == 66.04, a; w.append(((214.63, 66.04), a))
k.call('batch_add_wire', schematic=TOP, wires=[dict(x1=p[0], y1=p[1], x2=q[0], y2=q[1]) for p, q in w])
k.close(); print('done')
