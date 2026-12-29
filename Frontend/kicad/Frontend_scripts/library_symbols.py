"""Complete our symbols in library/FunRad.kicad_sym (direct edit, allowed by the user; KiCad closed). Run once:
python library_symbols.py FUNRAD.kicad_sym FOOTPRINT_NAME
- C0603_6.8nF_C0G, C0402_1nF_C0G, R0402_2.7R: footprint, LCSC number, ratings and readable text positions
- Wilkinson_1to2_5GHz8: new symbol of the round divider, same pins as Wilkinson_1_2
"""
import re, sys
from pathlib import Path
F = Path(sys.argv[1]); FOOT = sys.argv[2]; CRLF = b'\r\n' in F.read_bytes(); t = F.read_text(encoding='utf-8')


def block(name):
    i = t.index(f'\t(symbol "{name}"\n'); depth = 0; j = i
    while True:
        c = t[j]
        if c == '"':                                       # skip strings
            j += 1
            while t[j] != '"': j += 2 if t[j] == '\\' else 1
        depth += (c == '(')-(c == ')'); j += 1
        if c == ')' and depth == 0: return i, j


def prop(name, value, at='0 0 0', hide=True, size=1.27, left=False):
    return (f'\t\t(property "{name}" "{value}"\n\t\t\t(at {at})\n\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no)\n'+('\t\t\t(hide yes)\n' if hide else '')
            + f'\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size {size} {size})\n\t\t\t\t)\n'+('\t\t\t\t(justify left)\n' if left else '')+'\t\t\t)\n\t\t)\n')


def fields(name, props):
    """Replace all properties of a symbol, keep its pins and graphics."""
    global t
    i, j = block(name); s = t[i:j]
    a = s.index('\t\t(property "'); b = s.index(f'\t\t(symbol "{name}_')
    assert not re.sub(r'\t\t\(property "[\s\S]*?\n\t\t\)\n', '', s[a:b]).strip(), name
    t = t[:i]+s[:a]+''.join(props)+s[b:]+t[j:]


def passive(name, ref, value, foot, what, part, lcsc, maker, extra):
    fields(name, [prop('Reference', ref, '2.032 1.668 0', False, 1.27, True), prop('Value', value, '2.032 -0.3782 0', False, .8, True), prop('Footprint', foot), prop('Datasheet', ''),
                  prop('Description', what), prop('LCSC', lcsc), prop('Part', part), prop('Manufacturer', maker), prop('Class', 'Extended Component')]+[prop(a, b) for a, b in extra.items()])


cap = lambda v: {'Tolerance': '±5%', 'Temperature Coefficient': 'C0G', 'Voltage Rated': v}
passive('C0603_6.8nF_C0G', 'C', '6.8nF', 'PCM_JLCPCB:C_0603', '50V 6.8nF C0G ±5% 0603 ceramic capacitor, loop filter', 'CC0603JRNPO9BN682', 'C513559', 'YAGEO', cap('50V'))
passive('C0402_1nF_C0G', 'C', '1nF', 'PCM_JLCPCB:C_0402', '50V 1nF C0G ±5% 0402 ceramic capacitor, loop filter', 'CC0402JRNPO9BN102', 'C113780', 'YAGEO', cap('50V'))
passive('R0402_2.7R', 'R', '2.7Ω', 'PCM_JLCPCB:R_0402', '2.7Ω ±1% 62.5mW 0402 thick film resistor', '0402WGF270KTCE', 'C407695', 'UNI-ROYAL(Uniroyal Elec)', {'Tolerance': '±1%'})
NEW = 'Wilkinson_1to2_5GHz8'; assert f'(symbol "{NEW}"' not in t
i, j = block('Wilkinson_1_2'); s = t[i:j].replace('"Wilkinson_1_2', f'"{NEW}')
t = t[:j]+'\n'+s+t[j:]
fields(NEW, [prop('Reference', 'PD', '-1.27 4.826 0', False), prop('Value', 'Wilkinson 100Ω', '0.762 -5.08 0', False), prop('Footprint', f'Frontend:{FOOT}'), prop('Datasheet', ''),
             prop('Description', 'Wilkinson divider 1:2 for 5.8 GHz, round turns, contains its 100Ω 0402 resistor'), prop('LCSC', 'C25076'), prop('Part', '0402WGF1000TCE'),
             prop('Manufacturer', 'UNI-ROYAL(Uniroyal Elec)'), prop('Class', 'Basic Component')])
F.write_bytes(t.replace('\n', '\r\n').encode() if CRLF else t.encode()); print('done')
