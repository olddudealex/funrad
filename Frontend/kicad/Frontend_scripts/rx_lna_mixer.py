"""First half of the RX channel sheet (LNA and mixer) and the SMA connectors, through Konnect (KiCad closed).
python rx_lna_mixer.py PROJECT_FOLDER      Library parts first: library_rx.py.
The sheet is used four times: parts get the numbers of one channel, at the end Konnect's annotation gives the other three their own.
KICAD10_3RD_PARTY must point to a copy of the JLCPCB library converted by `kicad-cli sym upgrade` (else pins get tildes)."""
import os, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]/'FrontendPCBCouponRevC_scripts'))
os.environ.setdefault('KICAD10_3RD_PARTY', str(Path.home()/'Documents/KiCad/10.0/3rdparty'))
from konnect_client import K

root = Path(sys.argv[1]); SCH = str(root/'rx_channel.kicad_sch'); TOP = str(root/'Frontend.kicad_sch')
k = K('sch_components', 'sch_wiring', 'sch_batch', 'sch_hierarchy', 'sch_analysis')
R, C = 'PCM_JLCPCB-Resistors:0402,', 'PCM_JLCPCB-Capacitors:0402,'
have = {c['reference'] for c in k.call('list_schematic_components', schematic=SCH)['components']}; assert have == {'U8', 'U9', 'U10', 'U11'}, have
used = {r for p in root.glob('*.kicad_sch') for r in re.findall(r'\((?:reference|property "Reference") "([A-Z]+\d+)"', p.read_text(encoding='utf-8'))}
nxt = {p: max((int(r[len(p):]) for r in used if re.fullmatch(p+r'\d+', r)), default=0)+1 for p in ('R', 'C', 'L', 'T', 'TL')}; print('first new numbers', nxt)
parts, wires, power, labels, field, nocon = [], [], [], [], {}, []
def ref(p): n = nxt[p]; nxt[p] += 1; return f'{p}{n}'
def wire(*p):
    for a, b in zip(p, p[1:]): wires.append(dict(x1=round(a[0], 2), y1=round(a[1], 2), x2=round(b[0], 2), y2=round(b[1], 2)))
def gnd(x, y): power.append(('GND', x, y))
def cap(v, x, y, rot=0):
    r = ref('C'); parts.append(dict(reference=r, lib_id=C+v, x=x, y=y, rotation=rot))
    if rot: field[r] = dict(Reference=dict(x=x-3.3, y=y-2.79, rotation=90), Value=dict(x=x+3.3, y=y-2.79, rotation=90))
def bypass(v, x, y): cap(v, x, y+3.81); gnd(x, y+7.62)

# ---------------- page and the parts that were already there
k.call('set_schematic_page', schematic=SCH, size='A3')
k.call('update_symbols_from_library', schematic=SCH, references=['U8'])                 # QPL9504 now has its ground pad 9
Y = 76.2; X9, Y9, X9B, Y9B = 181.61, 82.55, 181.61, 134.62
k.call('move_region', schematic=SCH, x1=135, y1=40, x2=260, y2=100, dx=124.46, dy=0)     # room for the first half
k.call('move_region', schematic=SCH, x1=60, y1=50, x2=70, y2=60, dx=76.2-63.5, dy=80.01-55.88)
k.call('move_region', schematic=SCH, x1=95, y1=80, x2=105, y2=95, dx=X9B-100.33, dy=Y9B-88.9)
k.call('move_region', schematic=SCH, x1=95, y1=50, x2=105, y2=60, dx=X9-101.6, dy=Y9-55.88)

# ---------------- LNA
labels.append(('RX_IN', 25.4, Y, 180, 'input')); wire((25.4, Y), (34.29, Y)); cap('3.3pF', 38.1, Y, 90); wire((41.91, Y), (46.99, Y))
a = ref('TL'); parts.append(dict(reference=a, lib_id='Frontend:LineMatch_QPL9504_In_5GHz8', x=50.8, y=Y)); wire((54.61, Y), (66.04, Y))
b = ref('TL'); parts.append(dict(reference=b, lib_id='Frontend:LineMatch_QPL9504_Out_5GHz8', x=95.25, y=Y)); wire((86.36, Y), (91.44, Y)); wire((99.06, Y), (111.76, Y))
r = ref('R'); parts.append(dict(reference=r, lib_id=R+'3.9kΩ', x=60.96, y=64.77)); field[r] = dict(Reference=dict(x=62.738, y=63.77, rotation=0), Value=dict(x=62.738+.64*5, y=65.77, rotation=0))
wire((66.04, 73.66), (60.96, 73.66), (60.96, 68.58)); wire((60.96, 60.96), (60.96, 53.34), (48.26, 53.34)); power.append(('+5V', 60.96, 53.34)); bypass('1nF', 48.26, 53.34)
l = ref('L'); parts.append(dict(reference=l, lib_id='Frontend:L0402_12nH', x=106.68, y=68.58, footprint='PCM_JLCPCB:L_0402'))
wire((106.68, 72.39), (106.68, Y)); wire((106.68, 64.77), (106.68, 53.34), (127, 53.34)); power.append(('+5V', 106.68, 53.34)); bypass('1nF', 116.84, 53.34); bypass('100nF', 127, 53.34)
for y in (82.55, 85.09, 87.63): wire((86.36, y), (88.9, y))
wire((88.9, 82.55), (88.9, 91.44)); gnd(88.9, 91.44)
for y in (80.01, 85.09, 87.63): wire((66.04, y), (63.5, y))
wire((63.5, 80.01), (63.5, 91.44)); gnd(63.5, 91.44)                                      # shutdown pin low = always on
cap('3.3pF', 115.57, Y, 90)

# ---------------- mixer, RF side
t1 = ref('T'); parts.append(dict(reference=t1, lib_id='Frontend:Balun_HHM1907B1', x=134.62, y=Y+2.54)); wire((119.38, Y), (127, Y)); gnd(127, Y+5.08)
for y in (Y, Y+5.08): wire((142.24, y), (147.32, y)); cap('3.3pF', 151.13, y, 90)
wire((154.94, Y), (170.18, Y)); wire((154.94, Y+5.08), (162.56, Y+5.08), (162.56, Y+2.54), (170.18, Y+2.54))
# ---------------- mixer, LO side: balun mirrored, pin 3 to LOIP and pin 2 to LOIN, so the tracks do not cross on the board
L = 99.06; t2 = ref('T'); parts.append(dict(reference=t2, lib_id='Frontend:Balun_HHM1907B1', x=134.62, y=L+2.54, mirror='x')); field[t2] = dict(Reference=dict(x=134.62, y=L-4.318, rotation=0), Value=dict(x=134.62, y=L-2.54, rotation=0))
labels.append(('LO_IN', 111.76, L+5.08, 180, 'input')); wire((111.76, L+5.08), (127, L+5.08)); wire((127, L), (121.92, L)); gnd(121.92, L)
for y in (L, L+5.08): wire((142.24, y), (147.32, y)); cap('3.3pF', 151.13, y, 90)
wire((154.94, L), (162.56, L), (162.56, 87.63), (170.18, 87.63)); wire((154.94, L+5.08), (165.1, L+5.08), (165.1, 90.17), (170.18, 90.17))
# ---------------- mixer, outputs
for n, y in (('I_P', 76.2), ('I_N', 78.74), ('Q_P', 87.63), ('Q_N', 90.17)): wire((193.04, y), (200.66, y)); labels.append((n, 200.66, y, 0, None))
# ---------------- mixer, supply and ground
x, xr = X9B-12.7, X9B+12.7; y0 = Y9B-12.7; yv = Y9B+7.62
wire((x, y0), (163.83, y0)); gnd(163.83, y0); nocon.append((x, y0+5.08))                   # ENBL low = always on; ADJ open above 5 GHz
for i in range(11): wire((xr, y0+2.54*i), (xr+2.54, y0+2.54*i))
wire((xr+2.54, y0), (xr+2.54, y0+29.21)); gnd(xr+2.54, y0+29.21)
for d in (0, 2.54, 5.08): wire((x, yv+d), (165.1, yv+d))
wire((165.1, yv), (165.1, yv+5.08)); wire((165.1, yv), (99.06, yv)); power.append(('+5V', 99.06, yv))
for i in range(3): bypass('100nF', 99.06+22.86*i, yv); bypass('100pF', 110.49+22.86*i, yv)

d = k.call('batch_place_components', schematic=SCH, components=parts); assert not d.get('errors'), d['errors']
P = {}
for r_ in ('U8', 'U9', t1, t2): P.update({(r_, p['number']): (round(p['x'], 2), round(p['y'], 2)) for p in k.call('get_schematic_pin_locations', schematic=SCH, reference=r_)['pins']})
want = {('U8', '1'): (66.04, 73.66), ('U8', '2'): (66.04, Y), ('U8', '5'): (66.04, 80.01), ('U8', '7'): (86.36, Y), ('U8', '9'): (86.36, 82.55), ('U9', '22'): (170.18, Y), ('U9', '21'): (170.18, Y+2.54), ('U9', '9'): (170.18, 87.63), ('U9', '10'): (170.18, 90.17),
        ('U9', '3'): (193.04, 76.2), ('U9', '15'): (193.04, 90.17), ('U9', '7'): (x, y0), ('U9', '19'): (x, y0+5.08), ('U9', '6'): (x, yv), ('U9', '24'): (x, yv+5.08), ('U9', '2'): (xr, y0), ('U9', '25'): (xr, y0+25.4),
        (t1, '1'): (127, Y), (t1, '4'): (127, Y+5.08), (t1, '2'): (142.24, Y), (t2, '1'): (127, L+5.08), (t2, '4'): (127, L), (t2, '3'): (142.24, L), (t2, '2'): (142.24, L+5.08)}
bad = {n: (P.get(n), v) for n, v in want.items() if P.get(n) != (round(v[0], 2), round(v[1], 2))}; assert not bad, bad
k.call('batch_add_wire', schematic=SCH, wires=wires)
for x_, y_ in nocon: k.call('add_no_connect', schematic=SCH, x=x_, y=y_)
for n, x_, y_ in power: k.call('add_power_symbol', schematic=SCH, power_net=n, x=x_, y=y_)
num = lambda p: [int(n) for n in re.findall(r'"Reference" "#PWR0*(\d+)"', Path(p).read_text(encoding='utf-8'))]     # numbers must be unique in the project
first = max(n for p in root.glob('*.kicad_sch') if p.name != 'rx_channel.kicad_sch' for n in num(p))+1
for i, n in enumerate(sorted(num(SCH), reverse=True)): k.call('edit_schematic_component', schematic=SCH, reference=f'#PWR0{n}', new_reference=f'#PWR0{first+i}')
for n, x_, y_, rot, shape in labels: k.call('add_schematic_net_label', schematic=SCH, net=n, x=x_, y=y_, rotation=rot, **(dict(label_type='hierarchical_label', shape=shape) if shape else dict(label_type='net_label')))
for r_, p in field.items(): k.call('edit_schematic_component', schematic=SCH, reference=r_, field_placements=p)

for t, x_, y_ in (
 ('LNA QPL9504, 5 V, 55 mA\nMatched with copper lines only, see the note LNA Matching.\nInput piece: 1.6 x 0.8 mm at pin 2. Output piece: 1.8 x 3.4 mm at pin 7.\nPut the start of each piece on the centre of its LNA pad.\nCapacitors and choke at the places drawn in the footprints.\n3.9k at pin 1 sets 55 mA. Pin 5 low = always on.\nGrounded through the pad under it (pin 9): many vias there.\n1 nF directly at the 5 V side of the choke.', 25.4, 109.22),
 ('LNA RESULT at 5.8 GHz (simulated)\nGain 21.4 dB, noise figure 0.83 dB.\nReturn loss: input 8 dB, output 22 dB.\nLNA and mixer together: 1.65 dB noise figure.', 25.4, 132.08),
 ('BALUNS, 4.9 to 5.95 GHz\nPlace them and their capacitors directly at the mixer pins.\n3.3 pF blocks the DC voltage of the mixer inputs\nand is nearly a short at 5.8 GHz (datasheet: 100 pF).\nPin 2 to RFIP and pin 3 to RFIN, but pin 3 to LOIP\nand pin 2 to LOIN: so no tracks cross.\nUse the same connection and layout in all four channels.', 25.4, 147.32),
 ('MIXER ADL5380, 5 V, about 245 mA for each channel\nLO level about +1 dBm (allowed: -6 to +6 dBm).\nENBL low = always on. ADJ open: datasheet value above 5 GHz.\nOne 100 pF and one 100 nF at each supply pin.\nPad under the chip: nine ground vias.\nOutputs: about 3.2 V DC, 25 ohm for each pin.', 99.06, 160.02)):
    k.call('add_schematic_text', schematic=SCH, text=t, x=x_, y=y_, size=1.27, justify='left top')

# ---------------- order data: copy from the library symbols stored in the sheet
def blocks(s, head):
    for m in re.finditer(head, s):
        depth = 0
        for j in range(m.start()+m[0].index('('), len(s)):
            depth += (s[j] == '(')-(s[j] == ')')
            if depth == 0: break
        yield s[m.start():j+1]
Q = lambda b_: dict(re.findall(r'\(property "([^"]+)" "([^"]*)"', b_))
def order_data(sch, only):
    s = Path(sch).read_text(encoding='utf-8'); lib = {re.search(r'symbol "([^"]+)"', b_)[1]: Q(b_) for b_ in blocks(s, r'\n\t\t\(symbol "[^"]+"')}; edits = []
    for b_ in blocks(s, r'\n\t\(symbol\s*\(lib_id "'):
        q, l_ = Q(b_), lib[re.search(r'\(lib_id "([^"]+)"', b_)[1]]
        add = {n: l_[n] for n in ('LCSC', 'Manufacturer', 'Part', 'Tolerance', 'Class') if l_.get(n) and not q.get(n)}
        if add and only(q['Reference']): edits.append(dict(reference=q['Reference'], fields=add))
    if edits: k.call('batch_edit_schematic_components', schematic=sch, create_missing=True, edits=edits)
order_data(SCH, lambda r_: r_[0] not in 'U#')
n = k.call('annotate_schematic', schematic=SCH, resolve_duplicates=True); assert not n['unresolved'], n['unresolved']; print(n['message'])

# ---------------- top page: connectors of the coupon boards, sheet pins, LO nets
SMA = 'Frontend:SMA_BWSMA-KE-P001'; top_power = []
for j in ('J2', 'J3', 'J4', 'J5', 'J6'):
    pins = lambda: {p['number']: (round(p['x'], 2), round(p['y'], 2)) for p in k.call('get_schematic_pin_locations', schematic=TOP, reference=j)['pins']}
    old = pins(); k.call('replace_component', schematic=TOP, reference=j, new_lib_id=SMA); assert pins() == old, (j, old, pins())
    k.call('edit_schematic_component', schematic=TOP, reference=j, value='BWSMA-KE-P001', footprint=SMA+'_EdgeMount_Launch2026-12', datasheet='https://www.lcsc.com/product-detail/C496550.html', fields=dict(Description='SMA jack, edge/straddle mount for 1.6 mm board, DC-6 GHz, 50 Ohm, LCSC C496550'))
    top_power.append(old['2'])
    if j != 'J6':
        c, y = int(j[1])-1, old['1'][1]; sheet = f'RX Channel {c}'
        k.call('add_sheet_pin', schematic=TOP, sheet_name=sheet, pin_name='RX_IN', pin_type='input', side='right', x=166.37, y=y); k.call('add_sheet_pin', schematic=TOP, sheet_name=sheet, pin_name='LO_IN', pin_type='input', side='right', x=166.37, y=round(y+2.54, 2))
        k.call('batch_add_wire', schematic=TOP, wires=[dict(x1=166.37, y1=y, x2=old['1'][0], y2=y), dict(x1=166.37, y1=round(y+2.54, 2), x2=171.45, y2=round(y+2.54, 2)), dict(x1=133.35, y1=round(59.69+2.54*c, 2), x2=138.43, y2=round(59.69+2.54*c, 2))])
        for x_, y_ in ((171.45, y+2.54), (138.43, 59.69+2.54*c)): k.call('add_schematic_net_label', schematic=TOP, net=f'LO{c}', x=x_, y=round(y_, 2), rotation=0, label_type='net_label')
order_data(TOP, lambda r_: r_ in ('J2', 'J3', 'J4', 'J5', 'J6'))
before = set(num(TOP))
for x_, y_ in top_power: k.call('add_power_symbol', schematic=TOP, power_net='GND', x=x_, y=y_)
allnum = {int(n_) for p in root.glob('*.kicad_sch') for n_ in re.findall(r'"#PWR0*(\d+)"', p.read_text(encoding='utf-8'))}
for i, n_ in enumerate(sorted(set(num(TOP))-before, reverse=True)): k.call('edit_schematic_component', schematic=TOP, reference=f'#PWR0{n_}', new_reference=f'#PWR0{max(allnum)+1+i}')
k.close(); print('done')
