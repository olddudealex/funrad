"""Replace PD1 (TX/LO split) on the top page by the 1:2 divider with a 100 ohm resistor, through Konnect (KiCad closed).
python replace_pd1.py PROJECT_FOLDER"""
import re, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]/'FrontendPCBCouponRevC_scripts'))
from konnect_client import K

root = Path(sys.argv[1]); TOP = str(root/'Frontend.kicad_sch'); k = K('sch_components', 'sch_batch', 'sch_analysis')
pins = lambda: {p['number']: (round(p['x'], 2), round(p['y'], 2)) for p in k.call('get_schematic_pin_locations', schematic=TOP, reference='PD1')['pins']}
old = pins()
k.call('batch_delete_schematic_components', schematic=TOP, references=['PD1'])
d = k.call('batch_place_components', schematic=TOP, components=[dict(reference='PD1', lib_id='Frontend:Wilkinson_1to2_5GHz8', x=114.3, y=38.1, rotation=0)]); assert not d.get('errors'), d['errors']
assert pins() == old, (old, pins())                           # same pin positions, so the wires stay connected

# order data: copy from the library symbol stored in the sheet
def block(s, i):
    depth = 0
    for j in range(i, len(s)):
        depth += (s[j] == '(')-(s[j] == ')')
        if depth == 0: return s[i:j+1]
s = Path(TOP).read_text(encoding='utf-8'); P = lambda b: dict(re.findall(r'\(property "([^"]+)" "([^"]*)"', b))
lib = P(block(s, s.index('(symbol "Frontend:Wilkinson_1to2_5GHz8"')))
k.call('batch_edit_schematic_components', schematic=TOP, create_missing=True, edits=[dict(reference='PD1', fields={n: lib[n] for n in ('LCSC', 'Manufacturer', 'Part') if lib.get(n)})])
k.close(); print('done', old, {n: lib.get(n) for n in ('LCSC', 'Part')})
