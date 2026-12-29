"""Place, connect and annotate the Ramp Generator sheet through Konnect (schematic closed in KiCad).
python ramp_generator.py PROJECT_FOLDER      The parts that are on the sheet already stay; only U2 moves to make room.
Loop filter names (R1, R2, R4, C1, C2, C3) are those of Frontend/ti and of the note Saw Generator Design.
"""
import json, os, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]/'FrontendPCBCouponRevC_scripts'))
os.environ.setdefault('KICAD10_3RD_PARTY', str(Path.home()/'Documents/KiCad/10.0/3rdparty'))      # KiCad sets this itself; Konnect needs it for the JLCPCB library
from konnect_client import K

root = Path(sys.argv[1]); SCH = str(root/'ramp_generator.kicad_sch'); TOP = str(root/'Frontend.kicad_sch')
k = K('sch_components', 'sch_wiring', 'sch_batch', 'sch_hierarchy', 'sch_analysis', 'sch_export', 'library')
R, C = 'PCM_JLCPCB-Resistors:0402,', 'PCM_JLCPCB-Capacitors:'
have = {c['reference'] for c in k.call('list_schematic_components', schematic=SCH)['components']}
assert 'R1' not in have, 'already placed'
k.call('update_symbols_from_library', schematic=SCH, references=['U1'], allow_pin_moves=True)      # corrected library symbol: 22 = Vcp, 23 = no connect, 25 = exposed pad
u1 = next(c for c in k.call('list_schematic_components', schematic=SCH)['components'] if c['reference'] == 'U1')
where = lambda: {p['number']: (round(p['x'], 2), round(p['y'], 2)) for p in k.call('get_schematic_pin_locations', schematic=SCH, reference='U1')['pins']}
px, py = where()['24']                    # put CPout where this sheet expects it
at = u1.get('position', u1); k.call('move_schematic_component', schematic=SCH, reference='U1', x=round(at['x']+100.33-px, 4), y=round(at['y']+82.55-py, 4))
pins = where()
expected = {'9': (77.47, 82.55), '4': (77.47, 91.44), '5': (77.47, 93.98), '17': (77.47, 111.76), '23': (77.47, 114.3), '16': (77.47, 127.0), '22': (100.33, 91.44), '19': (100.33, 114.3), '25': (100.33, 129.54)}
assert all(pins.get(n) == v for n, v in expected.items()), f'U1 pins are not where the wires go: {pins}'
k.call('move_schematic_component', schematic=SCH, reference='U2', x=196.85, y=85.09)

parts, wires, power, labels, texts, nc = [], [], [], [], [], []
def part(ref, lib, x, y, rot=0): parts.append(dict(reference=ref, lib_id=lib, x=x, y=y, rotation=rot))
def wire(*p):
    for a, b in zip(p, p[1:]): wires.append(dict(x1=a[0], y1=a[1], x2=b[0], y2=b[1]))
def gnd(x, y): power.append(('GND', x, y))
def rail(name, x, y): power.append((name, x, y))

# reference oscillator, LVDS, differential into the PLL
wire((26.67, 90.17), (36.83, 90.17)); wire((31.75, 90.17), (31.75, 82.55), (36.83, 82.55))
part('C5', C+'0402,100nF', 26.67, 93.98); gnd(26.67, 97.79)
wire((54.61, 90.17), (57.15, 90.17), (57.15, 92.71)); nc.append((36.83, 87.63))
part('R5', R+'100Ω', 60.96, 80.01)
wire((54.61, 82.55), (55.88, 82.55), (55.88, 76.2), (64.77, 76.2)); wire((54.61, 85.09), (64.77, 85.09)); wire((60.96, 83.82), (60.96, 85.09))
part('C6', C+'0402,100nF', 68.58, 76.2, 90); part('C7', C+'0402,100nF', 68.58, 85.09, 90)
wire((72.39, 76.2), (74.93, 76.2), (74.93, 82.55), (77.47, 82.55)); wire((72.39, 85.09), (77.47, 85.09))
# feedback input
part('C8', C+'0402,10pF', 69.85, 91.44, 90); wire((73.66, 91.44), (77.47, 91.44)); wire((58.42, 91.44), (66.04, 91.44)); labels.append(('VCO_FB', 58.42, 91.44, 0, 'net_label', 'input'))
part('C9', C+'0402,10pF', 66.04, 99.06, 90); wire((77.47, 93.98), (74.93, 93.98), (74.93, 99.06), (69.85, 99.06))
part('R6', R+'51Ω', 54.61, 102.87); wire((62.23, 99.06), (54.61, 99.06)); gnd(54.61, 106.68)
# control lines to the FPGA
for n, y, s in (('PLL_TRIG1', 104.14, 'bidirectional'), ('PLL_TRIG2', 106.68, 'bidirectional'), ('PLL_MOD', 109.22, 'bidirectional'), ('PLL_MUXOUT', 111.76, 'bidirectional'),
                ('PLL_CE', 119.38, 'input'), ('PLL_CLK', 121.92, 'input'), ('PLL_DATA', 124.46, 'input'), ('PLL_LE', 127.0, 'input')):
    wire((77.47, y), (73.66, y)); labels.append((n, 73.66, y, 180, 'hierarchical_label', s))
# PLL supplies
wire((100.33, 91.44), (104.14, 91.44)); rail('+5V', 104.14, 91.44); nc.append((77.47, 114.3))
for y in (104.14, 106.68, 109.22, 111.76, 114.3): wire((100.33, y), (104.14, y))
wire((104.14, 101.6), (104.14, 114.3)); rail('+3.3V', 104.14, 101.6)
for y in (119.38, 121.92, 124.46, 127.0, 129.54): wire((100.33, y), (104.14, y))
wire((104.14, 119.38), (104.14, 132.08)); gnd(104.14, 132.08)
# loop filter around U24
wire((100.33, 82.55), (114.3, 82.55)); part('C1', C+'0603,8.2pF', 110.49, 86.36); gnd(110.49, 90.17)
part('R2', R+'470Ω', 118.11, 82.55, 90); wire((121.92, 82.55), (125.73, 82.55), (125.73, 87.63), (134.62, 87.63))
wire((129.54, 87.63), (129.54, 102.87), (132.08, 102.87)); part('C2', 'Frontend:C0603_6.8nF_C0G', 135.89, 102.87, 90)
wire((139.7, 102.87), (142.24, 102.87)); part('R1', R+'470Ω', 146.05, 102.87, 90); wire((149.86, 102.87), (153.67, 102.87), (153.67, 85.09))
wire((149.86, 85.09), (157.48, 85.09)); part('R4', 'Frontend:R0402_2.7R', 161.29, 85.09, 90)
wire((165.1, 85.09), (186.69, 85.09)); part('C3', 'Frontend:C0402_1nF_C0G', 171.45, 88.9); gnd(171.45, 92.71); labels.append(('VTUNE', 176.53, 85.09, 0, 'net_label', 'input'))
rail('+10V', 139.7, 77.47); gnd(139.7, 92.71)
# 2.5 V bias
part('R7', R+'10kΩ', 104.14, 63.5); rail('+5V', 104.14, 59.69); part('R8', R+'10kΩ', 104.14, 71.12); gnd(104.14, 74.93)
part('C10', C+'0603,10uF', 114.3, 71.12); gnd(114.3, 74.93); part('C11', C+'0402,100nF', 124.46, 71.12); gnd(124.46, 74.93)
wire((104.14, 67.31), (134.62, 67.31), (134.62, 82.55))
# VCO and divider
rail('+3V0', 196.85, 77.47); gnd(196.85, 92.71); nc.append((186.69, 87.63))
part('PD4', 'Frontend:Wilkinson_1to2_5GHz8', 222.25, 85.09); wire((207.01, 85.09), (215.9, 85.09))
wire((228.6, 83.82), (234.95, 83.82)); labels.append(('VCO_RF', 234.95, 83.82, 0, 'hierarchical_label', 'output'))
wire((228.6, 86.36), (231.14, 86.36), (231.14, 90.17), (241.3, 90.17)); labels.append(('VCO_FB', 232.41, 90.17, 0, 'net_label', 'input'))
# decoupling
Y = 148.59
def group(net, title, x, caps):
    for i, (ref, lib) in enumerate(caps): part(ref, C+lib, x+10.16*i, Y+3.81)
    end = x+10.16*(len(caps)-1); wire((x, Y), (end, Y)); wire((x, Y+7.62), (end, Y+7.62)); rail(net, x, Y); gnd(x, Y+7.62); texts.append((title, x-2.54, Y-7.62, 1.27))
group('+3.3V', 'U1 PLL, 3.3 V: 100 nF at each of pins 6, 7, 8, 18, 19', 30.48, [(f'C{n}', '0402,100nF') for n in range(12, 17)]+[('C17', '0603,10uF')])
group('+5V', 'U1 pin 22, charge pump, 5 V', 101.6, [('C18', '0402,100nF'), ('C19', '0603,10uF')])
group('+10V', 'U24 op amp, 10 V', 137.16, [('C20', '0402,100nF'), ('C21', '0402,1uF')])
group('+3V0', 'U2 VCO, 3.0 V, 27 mA: C22 closest to pin 20', 167.64, [('C22', '0402,100pF'), ('C23', '0402,100nF'), ('C24', '0603,10uF')])
# notes
texts += [
 ('REFERENCE\n100 MHz, LVDS: about 0.35 V per output, used differentially.\nR5 = LVDS termination, close to U1.\nOSCin* must not be grounded here.', 26.67, 55.88, 1.27),
 ('PLL FEEDBACK INPUT Fin\nAllowed: -5 ... +5 dBm.\nExpected: -1.4 dBm typical,\n-4.4 dBm with the weakest VCO,\nminus the loss of the track:\nkeep it short.\nC9 and R6 give Fin* the same 50 ohm.\nAll 0402, at the pins.', 13.97, 114.3, 1.27),
 ('LOOP FILTER (active, inverting)\nSet the charge pump polarity to NEGATIVE.\nfPD = 100 MHz, N = 58, Icp = 3.1 mA, Kvco = 75 MHz/V\nLoop bandwidth 304 kHz, phase margin 80 deg (PLLatinum).\nC1, C2 and C3 must be C0G. Keep the node at U24 pin 4 small.', 113.03, 113.03, 1.27),
 ('2.5 V BIAS = half of Vcp\nkeeps CPout in the middle of\nits 0.5 ... 4.5 V range.', 106.68, 49.53, 1.27),
 ('VTUNE\n2.5 ... 5.6 V for 5.7 ... 5.9 GHz.\nC3 close to U2; the VCO input\nadds about 17 pF.', 165.1, 100.33, 1.27),
 ('VCO OUTPUT\n+2 dBm typical, -1 dBm minimum.\nThe pin is AC coupled inside U2.', 190.5, 60.96, 1.27),
 ('FIRST WILKINSON DIVIDER\nHalf of the VCO power to the PLL (VCO_FB),\nhalf to the TX/LO divider PD1 (VCO_RF).\nEach output: -1.4 dBm typical.\nIts 100 ohm resistor (0402) is part of PD4.', 213.36, 100.33, 1.27)]

for r in parts:      # Konnect wants the footprint of parts whose library symbol has none
    r.update({'Frontend:C0603_6.8nF_C0G': dict(footprint='PCM_JLCPCB:C_0603'), 'Frontend:C0402_1nF_C0G': dict(footprint='PCM_JLCPCB:C_0402'), 'Frontend:R0402_2.7R': dict(footprint='PCM_JLCPCB:R_0402'),
              'Frontend:Wilkinson_1to2_5GHz8': dict(footprint='Frontend:Wilkinson_1to2_5GHz8_7.4x3.3mm')}.get(r['lib_id'], {}))
done = k.call('batch_place_components', schematic=SCH, components=parts)
assert not done.get('errors'), done['errors']
print('parts', len(parts))
print('wires', str(k.call('batch_add_wire', schematic=SCH, wires=wires))[:200])
for n, x, y in power: k.call('add_power_symbol', schematic=SCH, power_net=n, x=x, y=y)
for n, x, y, rot, kind, shape in labels: k.call('add_schematic_net_label', schematic=SCH, net=n, x=x, y=y, rotation=rot, label_type=kind, shape=shape)
for x, y in nc: k.call('add_no_connect', schematic=SCH, x=x, y=y)
for t, x, y, s in texts: k.call('add_schematic_text', schematic=SCH, text=t, x=x, y=y, size=s, justify='left top' if '\n' in t else 'left bottom')
own = {'C2': ('6.8nF', '±5%', 'C0G', '50V', 'C513559', 'CC0603JRNPO9BN682', 'YAGEO'), 'C3': ('1nF', '±5%', 'C0G', '50V', 'C113780', 'CC0402JRNPO9BN102', 'YAGEO'), 'R4': ('2.7Ω', '±1%', '', '', 'C407695', '0402WGF270KTCE', 'UNI-ROYAL(Uniroyal Elec)')}
edits = [dict(reference=r, value=v[0], fields={a: b for a, b in dict(Tolerance=v[1], **{'Temperature Coefficient': v[2], 'Voltage Rated': v[3]}, LCSC=v[4], Part=v[5], Manufacturer=v[6], Class='Extended Component').items() if b}) for r, v in own.items()]
edits.append(dict(reference='PD4', value='Wilkinson 100Ω', fields=dict(LCSC='C25076', Part='0402WGF1000TCE', Manufacturer='UNI-ROYAL(Uniroyal Elec)', Class='Basic Component')))
k.call('batch_edit_schematic_components', schematic=SCH, edits=edits, create_missing=True)
# readable names and values on the parts that lie on their side, and on our own symbols
for ref, x, y in [(p['reference'], p['x'], p['y']) for p in parts if p['rotation'] == 90]:
    dy = 2.79 if ref == 'R4' else -2.79
    place = dict(Reference=dict(x={'R1': x, 'R2': x+3.6}.get(ref, x-3.3), y=y+dy, rotation=90))
    if ref not in ('R1', 'R2'): place['Value'] = dict(x=x+3.3, y=y+dy, rotation=90)
    k.call('edit_schematic_component', schematic=SCH, reference=ref, field_placements=place)
k.call('edit_schematic_component', schematic=SCH, reference='C3', field_placements=dict(Reference=dict(x=175.26, y=87.88), Value=dict(x=175.26, y=89.92)))
# top page: pins of the sheet box, and VCO_RF to the TX/LO divider PD1
SHEET = 'Ramp Generator'
for i, (n, _, _, _, _, shape) in enumerate([l for l in labels if l[4] == 'hierarchical_label' and l[0] not in ('VCO_RF', 'PLL_MUXOUT')]):
    k.call('add_sheet_pin', schematic=TOP, sheet_name=SHEET, pin_name=n, pin_type=shape, side='left', x=66.04, y=25.4+2.54*i)
k.call('add_sheet_pin', schematic=TOP, sheet_name=SHEET, pin_name='VCO_RF', pin_type='output', side='right', x=101.6, y=38.1)
k.call('add_sheet_pin', schematic=TOP, sheet_name=SHEET, pin_name='PLL_MUXOUT', pin_type='bidirectional', side='right', x=101.6, y=27.94)
k.call('batch_add_wire', schematic=TOP, wires=[dict(x1=101.6, y1=38.1, x2=107.95, y2=38.1)])
k.close()
