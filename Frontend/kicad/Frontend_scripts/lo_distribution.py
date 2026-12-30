"""Place, connect and annotate the LO Distribution sheet through Konnect (KiCad closed).
python lo_distribution.py PROJECT_FOLDER      Replaces GALI-84+ and the old 1:4 divider by QPA9127 and three 1:2 dividers.
KICAD10_3RD_PARTY must point to a copy of the JLCPCB library converted by `kicad-cli sym upgrade` (else pins get tildes)."""
import os, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]/'FrontendPCBCouponRevC_scripts'))
os.environ.setdefault('KICAD10_3RD_PARTY', str(Path.home()/'Documents/KiCad/10.0/3rdparty'))
from konnect_client import K

root = Path(sys.argv[1]); SCH = str(root/'lo_distribution.kicad_sch'); TOP = str(root/'Frontend.kicad_sch')
k = K('sch_components', 'sch_wiring', 'sch_batch', 'sch_hierarchy', 'sch_analysis')
R, C, WILK = 'PCM_JLCPCB-Resistors:0402,', 'PCM_JLCPCB-Capacitors:0402,', 'Frontend:Wilkinson_1to2_5GHz8'
have = {c['reference'] for c in k.call('list_schematic_components', schematic=SCH)['components']}; assert have == {'U7', 'PD3'}, have
used = {r for p in root.glob('*.kicad_sch') for r in re.findall(r'"Reference" "([A-Z]+\d+)"', p.read_text(encoding='utf-8'))}
new = {'PD5', 'PD6', 'L2', *(f'C{i}' for i in range(44, 48)), *(f'R{i}' for i in range(22, 28))}; assert not new & used, new & used
k.call('batch_delete_schematic_components', schematic=SCH, references=['U7', 'PD3'])

parts, wires, power, labels = [], [], [], []
def part(ref, lib, x, y, rot=0, **more): parts.append(dict(reference=ref, lib_id=lib, x=x, y=y, rotation=rot, **more))
def wire(*p):
    for a, b in zip(p, p[1:]): wires.append(dict(x1=a[0], y1=a[1], x2=b[0], y2=b[1]))
def gnd(x, y): power.append(('GND', x, y))
def port(n, x, y, rot, shape): labels.append((n, x, y, rot, shape))
Y = 76.2; layout = {}
beside = lambda x, y, v: dict(Reference=dict(x=x+1.778, y=y-1, rotation=0), Value=dict(x=x+1.778+.64*len(v), y=y+1, rotation=0))
above = lambda x, y, a, b, dy: dict(Reference=dict(x=x+a, y=y+dy, rotation=90), Value=dict(x=x+b, y=y+dy, rotation=90))
def pad(x, series, left, right):                             # 3.3 dB pi attenuator around x
    part(series, R+'22Ω', x, Y, 90); layout[series] = above(x, Y, -1.28, 2.62, -2.1)
    for r, d in ((left, -7.62), (right, 7.62)): part(r, R+'300Ω', x+d, Y+3.81); gnd(x+d, Y+7.62); layout[r] = beside(x+d, Y+3.81, '300Ω')

port('LO_IN', 24.13, Y, 180, 'input'); wire((24.13, Y), (38.1, Y)); pad(41.91, 'R22', 'R23', 'R24'); wire((45.72, Y), (59.69, Y))
part('C44', C+'10pF', 63.5, Y, 90); layout['C44'] = above(63.5, Y, -3.3, 3.3, -2.79); wire((67.31, Y), (77.47, Y))
part('U7', 'Frontend:QPA9127', 87.63, 83.82)
wire((97.79, Y), (110.49, Y)); part('C45', C+'10pF', 114.3, Y, 90); layout['C45'] = above(114.3, Y, -3.3, 3.3, -2.79)
part('L2', 'Frontend:L0402_12nH', 105.41, 63.5, footprint='PCM_JLCPCB:L_0402'); wire((105.41, 67.31), (105.41, Y)); wire((105.41, 59.69), (105.41, 55.88), (125.73, 55.88)); power.append(('+5V', 105.41, 55.88))
part('C46', C+'1nF', 115.57, 59.69); part('C47', C+'100nF', 125.73, 59.69); gnd(115.57, 63.5); gnd(125.73, 63.5)
wire((118.11, Y), (129.54, Y)); pad(133.35, 'R25', 'R26', 'R27'); wire((137.16, Y), (152.4, Y))
for y in (86.36, 88.9, 91.44): wire((97.79, y), (100.33, y)); wire((77.47, y), (74.93, y))
wire((100.33, 86.36), (100.33, 95.25)); gnd(100.33, 95.25)
wire((77.47, 83.82), (74.93, 83.82), (74.93, 95.25)); gnd(74.93, 95.25)            # shutdown pin low = always on
part('PD3', WILK, 158.75, Y); part('PD5', WILK, 186.69, 63.5); part('PD6', WILK, 186.69, 88.9)
wire((165.1, 74.93), (171.45, 74.93), (171.45, 63.5), (180.34, 63.5)); wire((165.1, 77.47), (171.45, 77.47), (171.45, 88.9), (180.34, 88.9))
for n, y in (('LO1', 62.23), ('LO2', 64.77), ('LO3', 87.63), ('LO4', 90.17)): wire((193.04, y), (203.2, y)); port(n, 203.2, y, 0, 'output')

texts = [
 ('LO LEVELS at 5.8 GHz, typical\nLO_IN: -4.6 dBm (after two dividers).\nU7 output: +11 dBm.\nLO1 to LO4: about +1 dBm each, track loss not included.\nADL5380 LO input: -6 to +6 dBm.', 24.13, 107.95),
 ('ATTENUATORS, 3.3 dB each\nInput: sets the level and improves the match for PD1.\nOutput: improves the return loss of U7 from 3 to 9.6 dB.\nThe dividers isolate the four outputs only\nif their input sees about 50 ohm.', 24.13, 129.54),
 ('LO AMPLIFIER (datasheet circuit, same as on the VGA page)\n5 V, 70 mA. Pin 5 low = always on.\nL2 and C46 close to U7 pin 7.\nU7 is grounded only through the pad under it (pin 9):\nput many ground vias there.', 105.41, 107.95),
 ('1:4 DIVIDER = 3 x 1:2\nEach divider contains its 100 ohm resistor.\nPD3 to PD5 and PD3 to PD6: 0.37 mm tracks (50 ohm),\nequal lengths, round bends, no solder mask.\nSimulated: PD5 and PD6 centres 8.6 mm apart,\ntrack bends with 0.8 mm radius.', 105.41, 129.54)]

d = k.call('batch_place_components', schematic=SCH, components=parts); assert not d.get('errors'), d['errors']
pins = lambda r: {p['number']: (round(p['x'], 2), round(p['y'], 2)) for p in k.call('get_schematic_pin_locations', schematic=SCH, reference=r)['pins']}
u = pins('U7'); assert {n: u[n] for n in '2759'} == {'2': (77.47, Y), '7': (97.79, Y), '5': (77.47, 83.82), '9': (97.79, 86.36)}, u
for r, x, y in (('PD3', 158.75, Y), ('PD5', 186.69, 63.5), ('PD6', 186.69, 88.9)): assert sorted(pins(r).values()) == sorted([(round(x-6.35, 2), y), (round(x+6.35, 2), round(y-1.27, 2)), (round(x+6.35, 2), round(y+1.27, 2))]), (r, pins(r))
k.call('batch_add_wire', schematic=SCH, wires=wires)
for n, x, y in power: k.call('add_power_symbol', schematic=SCH, power_net=n, x=x, y=y)
num = lambda p: [int(n) for n in re.findall(r'"Reference" "#PWR0*(\d+)"', Path(p).read_text(encoding='utf-8'))]     # numbers must be unique in the project
first = max(n for p in root.glob('*.kicad_sch') if p.name != 'lo_distribution.kicad_sch' for n in num(p))+1
for i, n in enumerate(sorted(num(SCH), reverse=True)): k.call('edit_schematic_component', schematic=SCH, reference=f'#PWR0{n}', new_reference=f'#PWR0{first+i}')
for n, x, y, rot, shape in labels: k.call('add_schematic_net_label', schematic=SCH, net=n, x=x, y=y, rotation=rot, label_type='hierarchical_label', shape=shape)
for t, x, y in texts: k.call('add_schematic_text', schematic=SCH, text=t, x=x, y=y, size=1.27, justify='left top')
for r, p in layout.items(): k.call('edit_schematic_component', schematic=SCH, reference=r, field_placements=p)

# order data: copy from the library symbols stored in the sheet, L2 as L1 on the VGA page
def blocks(s, head):
    for m in re.finditer(head, s):
        depth = 0
        for j in range(m.start()+m[0].index('('), len(s)):
            depth += (s[j] == '(')-(s[j] == ')')
            if depth == 0: break
        yield s[m.start():j+1]
P = lambda b: dict(re.findall(r'\(property "([^"]+)" "([^"]*)"', b))
s = Path(SCH).read_text(encoding='utf-8'); lib = {re.search(r'symbol "([^"]+)"', b)[1]: P(b) for b in blocks(s, r'\n\t\t\(symbol "[^"]+"')}
edits = [dict(reference='L2', value='12nH', fields=dict(LCSC='C86128', Part='LQW15AN12NG00D', Manufacturer='Murata Electronics', Tolerance='±2%', Class='Extended Component'))]
for b in blocks(s, r'\n\t\(symbol\s*\(lib_id "(?:PCM_JLCPCB|Frontend:Wilk)'):
    q = P(b); l = lib[re.search(r'\(lib_id "([^"]+)"', b)[1]]; add = {n: l[n] for n in ('LCSC', 'Manufacturer', 'Part') if l.get(n) and not q.get(n)}
    if add: edits.append(dict(reference=q['Reference'], fields=add))
k.call('batch_edit_schematic_components', schematic=SCH, create_missing=True, edits=edits)

# top page: PD1 lower output to LO_IN, four outputs
k.call('add_sheet_pin', schematic=TOP, sheet_name='LO Distribution', pin_name='LO_IN', pin_type='input', side='left', x=97.79, y=66.04)
for n, y in (('LO1', 62.23), ('LO2', 64.77), ('LO3', 67.31), ('LO4', 69.85)): k.call('add_sheet_pin', schematic=TOP, sheet_name='LO Distribution', pin_name=n, pin_type='output', side='right', x=133.35, y=y)
a = next(v for v in ((round(p['x'], 2), round(p['y'], 2)) for p in k.call('get_schematic_pin_locations', schematic=TOP, reference='PD1')['pins']) if v[1] == 39.37)
path = [a, (a[0]+2.54, a[1]), (a[0]+2.54, 52.07), (92.71, 52.07), (92.71, 66.04), (97.79, 66.04)]
k.call('batch_add_wire', schematic=TOP, wires=[dict(x1=p[0], y1=p[1], x2=q[0], y2=q[1]) for p, q in zip(path, path[1:])])
k.close(); print('done')
