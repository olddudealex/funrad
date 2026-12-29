"""Place, connect and annotate the VGA sheet through Konnect (schematic closed in KiCad).
python vga.py PROJECT_FOLDER      U3 and U4 stay where they are. PA circuit: QPA9127 datasheet, evaluation board.
KICAD10_3RD_PARTY must point to a copy of the JLCPCB library converted by `kicad-cli sym upgrade` (else pins get tildes)."""
import os, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]/'FrontendPCBCouponRevC_scripts'))
os.environ.setdefault('KICAD10_3RD_PARTY', str(Path.home()/'Documents/KiCad/10.0/3rdparty'))
from konnect_client import K

root = Path(sys.argv[1]); SCH = str(root/'vga.kicad_sch'); TOP = str(root/'Frontend.kicad_sch')
k = K('sch_components', 'sch_wiring', 'sch_batch', 'sch_hierarchy', 'sch_analysis', 'library')
R, C = 'PCM_JLCPCB-Resistors:0402,', 'PCM_JLCPCB-Capacitors:0402,'
have = {c['reference'] for c in k.call('list_schematic_components', schematic=SCH)['components']}
assert have == {'U3', 'U4'}, have
k.call('update_symbols_from_library', schematic=SCH, references=['U3', 'U4'], allow_pin_moves=True)      # adds the ground pads under the chips
pins = {(r, p['number']): (round(p['x'], 2), round(p['y'], 2)) for r in ('U3', 'U4') for p in k.call('get_schematic_pin_locations', schematic=SCH, reference=r)['pins']}
want = {('U3', '5'): (96.52, 76.2), ('U3', '14'): (119.38, 76.2), ('U3', '2'): (119.38, 83.82), ('U3', '25'): (119.38, 86.36), ('U3', '1'): (96.52, 111.76), ('U4', '2'): (143.51, 76.2),
        ('U4', '7'): (163.83, 76.2), ('U4', '5'): (143.51, 83.82), ('U4', '9'): (163.83, 86.36), ('U4', '6'): (163.83, 91.44), ('U4', '8'): (143.51, 91.44)}
assert all(pins.get(n) == v for n, v in want.items()), pins

parts, wires, power, labels, texts = [], [], [], [], []
def part(ref, lib, x, y, rot=0): parts.append(dict(reference=ref, lib_id=lib, x=x, y=y, rotation=rot, **({'footprint': 'PCM_JLCPCB:L_0402'} if ref[0] == 'L' else {})))
def wire(*p):
    for a, b in zip(p, p[1:]): wires.append(dict(x1=a[0], y1=a[1], x2=b[0], y2=b[1]))
def gnd(x, y): power.append(('GND', x, y))
def port(n, x, y, rot, shape): labels.append((n, x, y, rot, shape))

# attenuator
wire((93.98, 76.2), (96.52, 76.2)); port('TX_IN', 93.98, 76.2, 180, 'input')
wire((76.2, 81.28), (96.52, 81.28)); power.append(('+3.3V', 76.2, 81.28))                                 # P/S high = serial
for n, y in (('ATT_CLK', 86.36), ('ATT_DATA', 88.9), ('ATT_LE', 91.44)): wire((88.9, y), (96.52, y)); port(n, 88.9, y, 180, 'input')
for i in range(7): wire((96.52, 96.52+2.54*i), (93.98, 96.52+2.54*i))
wire((93.98, 96.52), (93.98, 114.3)); gnd(93.98, 114.3)
wire((119.38, 83.82), (129.54, 83.82)); power.append(('+3.3V', 124.46, 83.82)); part('C25', C+'100nF', 129.54, 87.63); gnd(129.54, 91.44)
for i in range(11): wire((119.38, 86.36+2.54*i), (121.92, 86.36+2.54*i))
wire((121.92, 86.36), (121.92, 114.3)); gnd(121.92, 114.3)
# amplifier, as on the evaluation board
wire((119.38, 76.2), (127, 76.2)); part('C26', C+'10pF', 130.81, 76.2, 90); wire((134.62, 76.2), (143.51, 76.2))
wire((163.83, 76.2), (176.53, 76.2)); part('C27', C+'10pF', 180.34, 76.2, 90); wire((184.15, 76.2), (190.5, 76.2)); port('PA_OUT', 190.5, 76.2, 0, 'output')
part('L1', 'Frontend:L0402_12nH', 171.45, 63.5); wire((171.45, 67.31), (171.45, 76.2)); wire((171.45, 59.69), (171.45, 55.88), (191.77, 55.88)); power.append(('+5V', 171.45, 55.88))
part('C28', C+'1nF', 181.61, 59.69); part('C29', C+'100nF', 191.77, 59.69); gnd(181.61, 63.5); gnd(191.77, 63.5)
for x, e in ((163.83, 166.37), (143.51, 140.97)):
    for y in (86.36, 88.9, 91.44): wire((x, y), (e, y))
    wire((e, 86.36), (e, 95.25)); gnd(e, 95.25)
# shutdown
wire((143.51, 83.82), (138.43, 83.82), (138.43, 121.92)); wire((133.35, 121.92), (138.43, 121.92)); part('R9', R+'0Ω', 129.54, 121.92, 90)
wire((125.73, 121.92), (88.9, 121.92)); port('PA_SHDN', 88.9, 121.92, 180, 'input'); part('R10', R+'220kΩ', 138.43, 125.73); gnd(138.43, 129.54)
# notes
texts += [
 ('STEP ATTENUATOR\nSerial control: 8 bits, least significant bit first.\nUse 1 dB steps at 5.8 GHz. Insertion loss 2.4 dB typical.\nStarts at 31.75 dB after power-up.\nControl inputs: 3.6 V maximum.\nThe RF pins must stay at 0 V DC: every path\nconnected to PD1 needs its DC block.', 30.48, 135.89),
 ('PA SHUTDOWN\nLow or open = PA on (R10).\nHigh, 1.17 V or more = PA off.', 154.94, 121.92),
 ('POWER AMPLIFIER (datasheet circuit)\n5 V, 70 mA. At 5.8 GHz: gain 19 dB, P1dB about 17.5 dBm,\nreturn loss about 11 dB at the input, only 3 dB at the output.\nL1 and C28 close to U4 pin 7.\nGround vias under U4: the pad is its only RF ground.', 175.26, 86.36),
 ('TX LEVELS, typical\nTX_IN: -4.6 dBm (after two dividers).\nPA_OUT: +12 dBm at the 0 dB setting,\nabout +1 dBm at the 11 dB setting.', 175.26, 107.95)]

done = k.call('batch_place_components', schematic=SCH, components=parts); assert not done.get('errors'), done['errors']
print('wires', str(k.call('batch_add_wire', schematic=SCH, wires=wires))[:160])
for n, x, y in power: k.call('add_power_symbol', schematic=SCH, power_net=n, x=x, y=y)
import re                                                      # Konnect starts at #PWR01 on every page; the numbers must be unique in the project
num = lambda p: [int(n) for n in re.findall(r'"Reference" "#PWR0*(\d+)"', Path(p).read_text(encoding='utf-8'))]
first = max(n for p in root.glob('*.kicad_sch') if p.name != 'vga.kicad_sch' for n in num(p))+1
for i, n in enumerate(sorted(num(SCH), reverse=True)): k.call('edit_schematic_component', schematic=SCH, reference=f'#PWR0{n}', new_reference=f'#PWR0{first+i}')
for n, x, y, rot, shape in labels: k.call('add_schematic_net_label', schematic=SCH, net=n, x=x, y=y, rotation=rot, label_type='hierarchical_label', shape=shape)
for t, x, y in texts: k.call('add_schematic_text', schematic=SCH, text=t, x=x, y=y, size=1.27, justify='left top')
k.call('batch_edit_schematic_components', schematic=SCH, create_missing=True, edits=[dict(reference='L1', value='12nH', fields=dict(LCSC='C86128', Part='LQW15AN12NG00D', Manufacturer='Murata Electronics', Tolerance='±2%', Class='Extended Component'))])
# names and values: beside standing parts, above lying ones, never inside a resistor
lay = lambda x, y, dy=-2.79, a=-3.3, b=3.3: dict(Reference=dict(x=x+a, y=y+dy, rotation=90), Value=dict(x=x+b, y=y+dy, rotation=90))
place = {'C26': lay(130.81, 76.2), 'C27': lay(180.34, 76.2), 'R9': dict(Reference=dict(x=128.64, y=119.82, rotation=90), Value=dict(x=131.94, y=119.82, rotation=90)),
         'R10': dict(Reference=dict(x=140.21, y=124.73, rotation=0), Value=dict(x=140.21+.64*5, y=126.73, rotation=0))}
for r, p in place.items(): k.call('edit_schematic_component', schematic=SCH, reference=r, field_placements=p)
# top page: pins of the VGA box; the TX output of PD1 goes straight into TX_IN
for n, y in (('ATT_CLK', 25.4), ('ATT_DATA', 27.94), ('ATT_LE', 30.48), ('PA_SHDN', 33.02), ('TX_IN', 36.83)): k.call('add_sheet_pin', schematic=TOP, sheet_name='VGA', pin_name=n, pin_type='input', side='left', x=130.81, y=y)
k.call('add_sheet_pin', schematic=TOP, sheet_name='VGA', pin_name='PA_OUT', pin_type='output', side='right', x=171.45, y=36.83)
pd = {p['number']: (round(p['x'], 2), round(p['y'], 2)) for p in k.call('get_schematic_pin_locations', schematic=TOP, reference='PD1')['pins']}; print('PD1', pd)
a = next(v for v in pd.values() if v[1] == 36.83); k.call('batch_add_wire', schematic=TOP, wires=[dict(x1=a[0], y1=a[1], x2=130.81, y2=36.83)])
k.close()
