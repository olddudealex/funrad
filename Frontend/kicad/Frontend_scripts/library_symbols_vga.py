"""Library parts for the VGA page (direct edit of library/FunRad.kicad_sym, allowed by the user; KiCad closed). Run once:
python library_symbols_vga.py FUNRAD.kicad_sym
- QPA9127: pin 9 = ground pad under the chip (was missing), pins 1, 3, 8 may be grounded (datasheet: NC or GND), Shutdown = input, RFout = output
- PE43711B-Z: pin 25 = ground pad under the chip (was missing)
- L0402_12nH: new, PA choke, Murata LQW15AN12NG00D
"""
import re, sys
from pathlib import Path
F = Path(sys.argv[1]); CRLF = b'\r\n' in F.read_bytes(); t = F.read_text(encoding='utf-8')
FONT = lambda n: f'{n}(effects\n{n}\t(font\n{n}\t\t(size 1.27 1.27)\n{n}\t)\n{n})\n'


def block(name):
    i = t.index(f'\t(symbol "{name}"\n'); depth = 0; j = i
    while True:
        c = t[j]
        if c == '"':
            j += 1
            while t[j] != '"': j += 2 if t[j] == '\\' else 1
        depth += (c == '(')-(c == ')'); j += 1
        if c == ')' and depth == 0: return i, j


def pin(kind, at, length, name, number):
    return (f'\t\t\t(pin {kind} line\n\t\t\t\t(at {at})\n\t\t\t\t(length {length})\n\t\t\t\t(name "{name}"\n'+FONT('\t'*5)+f'\t\t\t\t)\n\t\t\t\t(number "{number}"\n'+FONT('\t'*5)+'\t\t\t\t)\n\t\t\t)\n')


def edit(name, add, changes={}):
    """Add pins; change type and name of existing pins {number: (type, name)}."""
    global t
    i, j = block(name); s = t[i:j]
    for n, (kind, label) in changes.items():
        s, k = re.subn(rf'\(pin \w+ line((?:(?!\(pin )[\s\S])*?)\(name "[^"]*"((?:(?!\(pin )[\s\S])*?\(number "{n}")', lambda m: f'(pin {kind} line{m[1]}(name "{label}"{m[2]}', s); assert k == 1, n
    end = s.rindex('\t\t)\n\t\t(embedded_fonts no)'); t = t[:i]+s[:end]+add+s[end:]+t[j:]


def prop(name, value, at='0 0 0', hide=True, size=1.27, left=False):
    return (f'\t\t(property "{name}" "{value}"\n\t\t\t(at {at})\n\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no)\n'+('\t\t\t(hide yes)\n' if hide else '')
            + f'\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size {size} {size})\n\t\t\t\t)\n'+('\t\t\t\t(justify left)\n' if left else '')+'\t\t\t)\n\t\t)\n')


edit('QPA9127', pin('power_in', '10.16 -2.54 180', 2.54, 'GND', '9'),
     {'1': ('passive', 'NC/GND'), '3': ('passive', 'NC/GND'), '8': ('passive', 'NC/GND'), '5': ('input', 'Shutdown'), '7': ('output', 'RFout')})
edit('PE43711B-Z', pin('power_in', '11.43 7.62 180', 2.54, 'GND', '25'))
N = 'L0402_12nH'; assert f'(symbol "{N}"' not in t
arc = lambda y: f'\t\t\t(arc\n\t\t\t\t(start 0 {y})\n\t\t\t\t(mid 0.6323 {round(y+.635, 3)})\n\t\t\t\t(end 0 {round(y+1.27, 2)})\n\t\t\t\t(stroke\n\t\t\t\t\t(width 0)\n\t\t\t\t\t(type default)\n\t\t\t\t)\n\t\t\t\t(fill\n\t\t\t\t\t(type none)\n\t\t\t\t)\n\t\t\t)\n'
new = (f'\t(symbol "{N}"\n\t\t(pin_numbers\n\t\t\t(hide yes)\n\t\t)\n\t\t(pin_names\n\t\t\t(offset 0)\n\t\t)\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(in_pos_files yes)\n\t\t(duplicate_pin_numbers_are_jumpers no)\n'
       + ''.join([prop('Reference', 'L', '1.2673 0.834 0', False, 1.27, True), prop('Value', '12nH', '1.2673 -1.2122 0', False, .8, True), prop('Footprint', 'PCM_JLCPCB:L_0402'), prop('Datasheet', ''),
                  prop('Description', '12nH ±2% 500mA 140mΩ 0402 wirewound inductor, self-resonance 5.5 GHz minimum, RF choke'), prop('LCSC', 'C86128'), prop('Part', 'LQW15AN12NG00D'),
                  prop('Manufacturer', 'Murata Electronics'), prop('Class', 'Extended Component'), prop('Tolerance', '±2%')])
       + f'\t\t(symbol "{N}_0_1"\n'+''.join(arc(y) for y in (-2.54, -1.27, 0, 1.27))+f'\t\t)\n\t\t(symbol "{N}_1_1"\n'+pin('passive', '0 3.81 270', 1.27, '', '1')+pin('passive', '0 -3.81 90', 1.27, '', '2')+'\t\t)\n\t\t(embedded_fonts no)\n\t)\n')
i, j = block('HMC431'); t = t[:j]+'\n'+new.rstrip('\n')+t[j:]
F.write_bytes(t.replace('\n', '\r\n').encode() if CRLF else t.encode()); print('done')
