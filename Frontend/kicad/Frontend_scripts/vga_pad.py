"""3 dB resistor attenuator between the PA and PA_OUT on the VGA sheet, through Konnect (KiCad closed). Run after vga.py:
python vga_pad.py PROJECT_FOLDER
Pi circuit, 22 ohm in series, 300 ohm to ground on both sides: 3.3 dB, return loss 30 dB. Bypass: R11 = 0 ohm, R12 and R13 not fitted."""
import os, re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]/'FrontendPCBCouponRevC_scripts'))
os.environ.setdefault('KICAD10_3RD_PARTY', str(Path.home()/'Documents/KiCad/10.0/3rdparty'))
from konnect_client import K

root = Path(sys.argv[1]); SCH = str(root/'vga.kicad_sch'); R = 'PCM_JLCPCB-Resistors:0402,'
k = K('sch_components', 'sch_wiring', 'sch_batch', 'sch_analysis')
have = {c['reference'] for c in k.call('list_schematic_components', schematic=SCH)['components']}
used = {r for p in root.glob('*.kicad_sch') for r in re.findall(r'"Reference" "(R\d+)"', p.read_text(encoding='utf-8'))}
assert 'C27' in have and not {'R11', 'R12', 'R13'} & used, used
old = re.findall(r'\(text "(POWER AMPLIFIER|TX LEVELS)(?:[^"\\]|\\.)*"[\s\S]*?\(uuid "([^"]+)"\)', Path(SCH).read_text(encoding='utf-8')); assert len(old) == 2, old
print(str(k.call('batch_delete', schematic=SCH, uuids=[u for _, u in old]))[:200])
k.call('delete_schematic_net_label', schematic=SCH, net='PA_OUT', x=190.5, y=76.2)
k.call('delete_schematic_wire', schematic=SCH, x1=184.15, y1=76.2, x2=190.5, y2=76.2)
w = lambda a, b, y=76.2: dict(x1=a, y1=y, x2=b, y2=y)
done = k.call('batch_place_components', schematic=SCH, components=[dict(reference=r, lib_id=R+v, x=x, y=y, rotation=a) for r, v, x, y, a in
              (('R11', '22Ω', 195.58, 76.2, 90), ('R12', '300Ω', 187.96, 80.01, 0), ('R13', '300Ω', 203.2, 80.01, 0))]); assert not done.get('errors'), done['errors']
k.call('batch_add_wire', schematic=SCH, wires=[w(184.15, 191.77), w(199.39, 208.28)])
n = max(int(x) for p in root.glob('*.kicad_sch') for x in re.findall(r'"Reference" "#PWR0*(\d+)"', p.read_text(encoding='utf-8')))
refs = lambda: set(re.findall(r'"Reference" "(#PWR\d+)"', Path(SCH).read_text(encoding='utf-8')))
for i, x in enumerate((187.96, 203.2)):                     # Konnect takes the first number that is free on this page only
    before = refs(); k.call('add_power_symbol', schematic=SCH, power_net='GND', x=x, y=83.82); new, = refs()-before
    if new != f'#PWR0{n+1+i}': k.call('edit_schematic_component', schematic=SCH, reference=new, new_reference=f'#PWR0{n+1+i}')
k.call('add_schematic_net_label', schematic=SCH, net='PA_OUT', x=208.28, y=76.2, rotation=0, label_type='hierarchical_label', shape='output')
for r, v, x in (('R12', '300Ω', 187.96), ('R13', '300Ω', 203.2)):
    k.call('edit_schematic_component', schematic=SCH, reference=r, field_placements=dict(Reference=dict(x=x+1.778, y=79.01, rotation=0), Value=dict(x=x+1.778+.64*len(v), y=81.01, rotation=0)))
k.call('edit_schematic_component', schematic=SCH, reference='R11', field_placements=dict(Reference=dict(x=194.3, y=74.1, rotation=90), Value=dict(x=198.2, y=74.1, rotation=90)))
for t, y in (('POWER AMPLIFIER (datasheet circuit)\n5 V, 70 mA. At 5.8 GHz: gain 19 dB, P1dB about 17.5 dBm,\nreturn loss about 11 dB at the input, only 3 dB at the output.\nL1 and C28 close to U4 pin 7.\nU4 is grounded only through the pad under it (pin 9):\nput many ground vias there.', 92.71),
             ('OUTPUT ATTENUATOR, 3.3 dB\nImproves the output return loss from 3 dB to more than 9 dB.\nTo bypass: R11 = 0 ohm, R12 and R13 not fitted.', 109.22),
             ('TX LEVELS, typical\nTX_IN: -4.6 dBm (after two dividers).\nPA_OUT: +8.7 dBm at the 0 dB setting,\nabout +1 dBm at the 8 dB setting.', 134.62)):
    k.call('add_schematic_text', schematic=SCH, text=t, x=175.26, y=y, size=1.27, justify='left top')
k.close(); print('done')
