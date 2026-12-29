"""Parts that the PCM_JLCPCB libraries do not have, added to the FunRad symbol library through Konnect. python library_parts.py LIBRARY.kicad_sym
Konnect cannot write the Footprint and the LCSC field of a library symbol; the placed parts get them in ramp_generator.py."""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]/'FrontendPCBCouponRevC_scripts'))
from konnect_client import K
k = K('library'); lib = sys.argv[1]
p = lambda x, y: dict(x=x, y=y)
line = lambda a, b, w=.3: dict(type='line', start=p(*a), end=p(*b), stroke_width_mm=w)
CAP = [line((-1.27, .635), (1.27, .635), .254), line((-1.27, -.635), (1.27, -.635), .254), line((0, .635), (0, 1.27), .15), line((0, -.635), (0, -1.27), .15)]
RES = [dict(type='rect', start=p(-1.016, 2.54), end=p(1.016, -2.54), stroke_width_mm=.254, fill='none')]
pins = lambda n: [dict(number='1', name='', type='passive', x=0, y=3.81, angle=270, length=n), dict(number='2', name='', type='passive', x=0, y=-3.81, angle=90, length=n)]
for name, value, prefix, body in (('C0603_6.8nF_C0G', '6.8nF', 'C', CAP), ('C0402_1nF_C0G', '1nF', 'C', CAP), ('R0402_2.7R', '2.7Ω', 'R', RES)):
    print(str(k.call('create_symbol', library_path=lib, name=name, value=value, reference_prefix=prefix, pins=pins(1.27 if prefix == 'R' else 2.54), graphics=body, show_pin_names=False, show_pin_numbers=False))[:300])
k.close()
