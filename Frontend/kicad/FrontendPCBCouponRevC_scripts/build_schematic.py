"""Schematic of revision C through Konnect, on the empty project.  python build_schematic.py Couplers|Lines"""
import sys
import layout as L
from build_library import COUPLER_SYMBOL, COUPLERS, LAUNCH, project
from konnect_client import K

# structure: (column, row) and the note printed beside it
SPOT = {'COUPLER 13.6 *': (0, 0, 'solder first'), 'COUPLER 14.0': (1, 0, 'if the 13.6 mm coupler peaks above 5.8 GHz'),
        'LONG 89.5 mm': (0, 3, 'if loss or Dk look different from revision B'),
        'A 10 mm *': (0, 0, 'solder first'), 'A 17 mm *': (0, 1, 'solder first'), 'B 10 mm': (1, 0, 'if launch A is worse than -30 dB'),
        'B 17 mm': (1, 1, 'if launch A is worse than -30 dB'), 'SHORT *': (0, 2, 'solder first'),
        'C 10 mm': (2, 0, 'if launch A is worse than -30 dB'), 'C 17 mm': (2, 1, 'if launch A is worse than -30 dB'), '50 OHM': (1, 2, 'to choose a load for the radar')}

if __name__ == '__main__':
    L.use(sys.argv[1]); SCH = project(sys.argv[1])[1]
    k = K('sch_components', 'sch_batch', 'sch_wiring', 'sch_hierarchy', 'sch_export', 'sch_analysis')
    print(k.call('set_schematic_page', schematic=SCH, size='A3', check=False))
    parts, nets, texts = [], {}, []
    pin = lambda net, ref, n: nets.setdefault(net, []).append(dict(reference=ref, pin_number=str(n)))
    for s in L.STRUCTURES:
        col, row, note = SPOT[s['name']]
        x0, y0 = 38.1+col*127, 45.72+row*45.72
        w, l = L.OPENING[s['launch']]
        texts += [(f"{s['name'].strip(' *')} | launch {s['launch']}, L2 opening {w:g} x {l:g} mm", x0-12.7, y0-15.24), (note, x0-12.7, y0-11.43)]
        for i, (ref, _, _, _, net) in enumerate(s['ports']):
            parts.append(dict(lib_id='Frontend:SMA_BWSMA-KE-P001', reference=ref, value='BWSMA-KE-P001', footprint=f'Frontend:{LAUNCH}',
                              x=x0+(i % 2)*(78.74 if 'coupler' in s else 50.8), y=y0+(i//2)*40.64, rotation=0))
            pin(net, ref, 1); pin('GND', ref, 2)
        if 'coupler' in s:
            ref, _, _, _, length = s['coupler']
            parts.append(dict(lib_id=f'Frontend:{COUPLER_SYMBOL}', reference=ref, value=f'Half-wave {length:g} mm', footprint=f'Frontend:{COUPLERS[length]}', x=x0+39.37, y=y0+20.32, rotation=0))
            for n, net in enumerate(s['nets'], 1):
                pin(net, ref, n)
        if s.get('resistor'):
            parts.append(dict(lib_id='Device:R', reference=s['resistor'], value='49.9 1%', footprint='Resistor_SMD:R_0402_1005Metric', x=x0+50.8, y=y0, rotation=0))
            pin('LOAD', s['resistor'], 1); pin('GND', s['resistor'], 2)
    print(str(k.call('batch_place_components', schematic=SCH, components=parts))[:300])
    for net, pins in nets.items():
        k.call('batch_connect_to_net', schematic=SCH, net_name=net, pins=pins, stub_length=2.54)
    for t, x, y in texts:
        k.call('add_schematic_text', schematic=SCH, text=t, x=x, y=y)
    k.call('reset_schematic_field_positions', schematic=SCH, check=False)
    k.close()
