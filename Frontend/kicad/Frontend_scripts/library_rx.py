"""Library parts for the RX channel page.   python library_rx.py LIBRARY_FOLDER      KiCad closed. Run once.
New:     LineMatch_QPL9504_In_5GHz8, LineMatch_QPL9504_Out_5GHz8 (copper only, sizes from the EMerge simulation in Frontend/emerge/lna_match),
         Balun_HHM1907B1 (TDK, 4.9-5.95 GHz), each with its footprint.
Changed: QPL9504: pin 9 = ground pad under the chip (was missing), pins 3, 4, 6, 8 may be grounded (datasheet: not connected inside), Shutdown = input, RFout = output, datasheet link."""
import re, sys
from pathlib import Path
LIB = Path(sys.argv[1]); PRETTY = LIB/'FunRad.pretty'
W, NECK_W, NECK, PIN = .37, .25, .5, .70                    # 50 ohm track; neck = LNA pad width; neck length from the pad centre; LNA pad length
PAD_L, PAD_W, PITCH = .56, .62, 1.0                         # JLCPCB 0402 pads
GAP, NOPOUR, DAM, h = 1.12, .5, .19, W/2                    # GAP: output, wide piece to capacitor pad
r4 = lambda v: f'{round(v, 4)+0:g}'
def xy(sign, *p): return ' '.join(f'(xy {r4(sign*x)} {r4(y)})' for x, y in p)


def line_match(name, sign, w, l, gap, choke, descr, pin):
    """Everything is drawn for +x and multiplied by sign: the input piece leaves the LNA to the left, the output piece to the right."""
    end = NECK+l; x1 = end+gap; xc = x1+PAD_L/2+PITCH/2+(.05 if choke else 0)       # xc: capacitor, 0.05 mm more at the output so that its courtyard does not touch the one of the choke
    mid = xc-PITCH/2; join = end+.2; ch = end+.61; cy = h+PAD_L/2
    pad = lambda n, a, b, y0, y1, extra='': f'  (pad "{n}" smd rect (at {r4(sign*(a+b)/2)} {r4((y0+y1)/2)}) (size {r4(b-a)} {r4(y1-y0)}) (layers "F.Cu"){extra})\n'
    c15 = ' (clearance 0.15)'
    pads = pad(1, 0, NECK+.05, -NECK_W/2, NECK_W/2, c15)+pad(1, NECK, end, -w/2, w/2, c15)+pad(2, join, mid, -h, h)
    if choke: pads += pad(2, ch-.25, ch+.25, 0, cy)          # ends in the middle of the choke pad
    m0, m1 = NECK+.05, (ch-PAD_W/2-DAM if choke else x1-DAM); b = .05
    mask = xy(sign, (m0, -w/2-b), (end+b, -w/2-b), (end+b, -h-b), (m1, -h-b), (m1, h+b), (end+b, h+b), (end+b, w/2+b), (m0, w/2+b))
    c = .1; crt = xy(sign, (.62, -w/2-c), (end+c, -w/2-c), (end+c, w/2+c), (.62, w/2+c))
    n = NOPOUR; z1 = x1-.1
    if choke: zone = xy(sign, (PIN/2, -w/2-n), (end+n, -w/2-n), (end+n, -h-n), (z1, -h-n), (z1, h+n), (end+n, h+n), (end+n, w/2+n), (PIN/2, w/2+n))
    else: zone = xy(sign, (PIN/2, -w/2-n), (end+n, -w/2-n), (end+n, w/2+n), (PIN/2, w/2+n))
    fab = lambda x, y, dx, dy: f'  (fp_rect (start {r4(sign*x-dx)} {r4(y-dy)}) (end {r4(sign*x+dx)} {r4(y+dy)}) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))\n'
    txt = lambda s, x, y: f'  (fp_text user "{s}" (at {r4(sign*x)} {r4(y)} 0) (layer "F.Fab") (effects (font (size 0.5 0.5) (thickness 0.08))))\n'
    parts = fab(xc, 0, .5, .25)+txt('3.3pF', xc, -.8)
    if choke: parts += fab(ch, cy+PITCH/2, .25, .5)+txt('12nH', ch+1.3, cy+PITCH/2)
    (PRETTY/f'{name}.kicad_mod').write_text(f'''(footprint "{name}"
  (version 20240108)
  (generator "konnect")
  (layer "F.Cu")
  (descr "{descr} Copper only, simulated on FR-4, 0.21 mm above a closed L2 ground. Put the footprint origin on the centre of the pin {pin} pad. Pad 1: LNA pin. Pad 2: 50 ohm side, parts at the places drawn on F.Fab. The wide piece is 0.15 mm away from the neighbouring LNA pads (local clearance). No solder mask on the wide piece. Rule area: no copper pour on F.Cu beside the piece.")
  (attr exclude_from_pos_files exclude_from_bom allow_soldermask_bridges)
  (net_tie_pad_groups "1,2")
  (tags "RF match line 5.8GHz net-tie QPL9504")
  (fp_poly (pts {xy(sign, (end-.05, -h), (join+.05, -h), (join+.05, h), (end-.05, h))}) (stroke (width 0) (type solid)) (fill solid) (layer "F.Cu"))
  (fp_poly (pts {mask}) (stroke (width 0) (type solid)) (fill solid) (layer "F.Mask"))
{pads}  (fp_poly (pts {crt}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
{parts}  (fp_text reference "REF**" (at {r4(sign*(NECK+max(l/2, 1.1)))} {r4(-w/2-.85)} 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "{name}" (at {r4(sign*2.5)} 3.4 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
  (zone (net 0) (net_name "") (layer "F.Cu") (name "Line match, no pour") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25)
    (keepout (tracks allowed) (vias allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))
    (polygon (pts {zone})))
)
''', encoding='utf-8', newline='\n')
    print(name, 'capacitor centre', round(sign*xc, 3), ('choke centre %.3f %.3f' % (ch, cy+PITCH/2)) if choke else '')


FI, FO, FB = 'LineMatch_QPL9504_In_5GHz8_1.6x0.8mm', 'LineMatch_QPL9504_Out_5GHz8_1.8x3.4mm', 'Balun_TDK_HHM1907B1_1.0x0.5mm'
line_match(FI, -1, 1.6, .8, .30, False, 'Input match of the QPL9504 LNA for 5.8 GHz: neck 0.25 mm wide to 0.5 mm from the pad centre, then a line piece 1.6 mm wide and 0.8 mm long. Series capacitor 3.3 pF 0402 (DC block).', 2)
line_match(FO, 1, 1.8, 3.4, GAP, True, 'Output match of the QPL9504 LNA for 5.8 GHz: neck 0.25 mm wide to 0.5 mm from the pad centre, then a line piece 1.8 mm wide and 3.4 mm long. Series capacitor 3.3 pF 0402 (DC block) and 12 nH 0402 choke to 5 V.', 7)

pads = ''.join(f'  (pad "{n}" smd rect (at {x} {y}) (size 0.3 0.35) (layers "F.Cu" "F.Paste" "F.Mask"))\n' for n, x, y in ((1, -.25, .275), (2, .25, .275), (3, .25, -.275), (4, -.25, -.275)))
(PRETTY/f'{FB}.kicad_mod').write_text(f'''(footprint "{FB}"
  (version 20240108)
  (generator "konnect")
  (layer "F.Cu")
  (descr "TDK HHM1907B1 multilayer balun, 4900-5950 MHz, 1.0 x 0.5 mm. Land pattern from the datasheet of April 2015. Pad 1: 50 ohm input, pads 2 and 3: balanced side, pad 4: ground. The mark on the part is at the side of pads 1 and 4.")
  (tags "balun RF 5GHz 0402 TDK")
  (attr smd)
{pads}  (fp_rect (start -0.5 -0.25) (end 0.5 0.25) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
  (fp_rect (start -0.36 -0.11) (end -0.09 0.11) (stroke (width 0.05) (type solid)) (fill solid) (layer "F.Fab"))
  (fp_circle (center -0.8 0.275) (end -0.72 0.275) (stroke (width 0.12) (type solid)) (fill solid) (layer "F.SilkS"))
  (fp_rect (start -0.75 -0.7) (end 0.75 0.7) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (fp_text reference "REF**" (at 0 -1.4 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "{FB}" (at 0 1.6 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
  (fp_text user "${{REFERENCE}}" (at 0 0 0) (layer "F.Fab") (effects (font (size 0.25 0.25) (thickness 0.04))))
)
''', encoding='utf-8', newline='\n')

# ---------------- symbols
F = LIB/'FunRad.kicad_sym'; raw = F.read_bytes(); CRLF = b'\r\n' in raw; t = raw.decode('utf-8').replace('\r\n', '\n')
font = lambda n: f'{n}(effects\n{n}\t(font\n{n}\t\t(size 1.27 1.27)\n{n}\t)\n{n})\n'
def prop(name, value, at='0 0 0', show=False):
    return f'\t\t(property "{name}" "{value}"\n\t\t\t(at {at})\n\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no)\n'+('' if show else '\t\t\t(hide yes)\n')+font('\t\t\t')+'\t\t)\n'
def pin(name, number, at, length=1.27, kind='passive'):
    return f'\t\t\t(pin {kind} line\n\t\t\t\t(at {at})\n\t\t\t\t(length {length})\n\t\t\t\t(name "{name}"\n'+font('\t'*5)+f'\t\t\t\t)\n\t\t\t\t(number "{number}"\n'+font('\t'*5)+'\t\t\t\t)\n\t\t\t)\n'
shape = lambda head, body, width, fill: f'\t\t\t({head}\n{body}\t\t\t\t(stroke\n\t\t\t\t\t(width {width})\n\t\t\t\t\t(type default)\n\t\t\t\t)\n\t\t\t\t(fill\n\t\t\t\t\t(type {fill})\n\t\t\t\t)\n\t\t\t)\n'
rect = lambda x0, y0, x1, y1, width=0, fill='outline': shape('rectangle', f'\t\t\t\t(start {x0} {y0})\n\t\t\t\t(end {x1} {y1})\n', width, fill)
arc = lambda x, y, s: shape('arc', f'\t\t\t\t(start {x} {y})\n\t\t\t\t(mid {round(x+s*.635, 3)} {round(y+.635, 3)})\n\t\t\t\t(end {x} {round(y+1.27, 2)})\n', .2, 'none')
seg = lambda *p: shape('polyline', '\t\t\t\t(pts\n\t\t\t\t\t'+' '.join(f'(xy {x} {y})' for x, y in p)+'\n\t\t\t\t)\n', .2, 'none')
def symbol(name, bom, props, art, pins, hide='(hide yes)'):
    assert f'(symbol "{name}"' not in t, name
    return (f'\t(symbol "{name}"\n\t\t(pin_names\n\t\t\t(offset 0)\n\t\t\t{hide}\n\t\t)\n\t\t(exclude_from_sim no)\n\t\t(in_bom {bom})\n\t\t(on_board yes)\n\t\t(in_pos_files {bom})\n\t\t(duplicate_pin_numbers_are_jumpers no)\n'
            + props+f'\t\t(symbol "{name}_0_1"\n{art}\t\t)\n\t\t(symbol "{name}_1_1"\n{pins}\t\t)\n\t\t(embedded_fonts no)\n\t)\n')
line = lambda s: prop('Reference', 'TL', '0 4.572 0', True)+prop('Value', 'Line match', '0 2.794 0', True)+s
new = symbol('LineMatch_QPL9504_In_5GHz8', 'no', line(prop('Footprint', f'Frontend:{FI}')+prop('Datasheet', '')+prop('Description', 'Input match of the QPL9504 for 5.8 GHz: line piece 1.6 mm wide, 0.8 mm long. Pin 1 to the LNA (RFin), pin 2 to a 3.3 pF series capacitor. Copper only, nothing to solder')),
             rect(-2.54, .381, 2.54, -.381)+rect(.381, 1.524, 1.397, -1.524), pin('IC', 1, '3.81 0 180')+pin('Line', 2, '-3.81 0 0'))
new += symbol('LineMatch_QPL9504_Out_5GHz8', 'no', line(prop('Footprint', f'Frontend:{FO}')+prop('Datasheet', '')+prop('Description', 'Output match of the QPL9504 for 5.8 GHz: line piece 1.8 mm wide, 3.4 mm long. Pin 1 to the LNA (RFout), pin 2 to the 12 nH choke and a 3.3 pF series capacitor. Copper only, nothing to solder')),
              rect(-2.54, .381, 2.54, -.381)+rect(-1.651, 1.651, 1.651, -1.651), pin('IC', 1, '-3.81 0 0')+pin('Line', 2, '3.81 0 180'))
coil = lambda x, s: ''.join(arc(x, y, s) for y in (-2.54, -1.27, 0, 1.27))
balun = symbol('Balun_HHM1907B1', 'yes', prop('Reference', 'T', '0 6.858 0', True)+prop('Value', 'HHM1907B1', '0 5.08 0', True)+prop('Footprint', f'Frontend:{FB}')+prop('Datasheet', 'https://product.tdk.com/en/search/rf/rf/balun/info?part_no=HHM1907B1')
               + prop('Description', 'Balun 4900-5950 MHz, 50 ohm unbalanced to 50 ohm balanced, 0.8 dB maximum loss, 1.0 x 0.5 mm. Pin 1: input, pins 2 and 3: balanced side, pin 4: ground')
               + prop('LCSC', 'C531388')+prop('Part', 'HHM1907B1')+prop('Manufacturer', 'TDK'),
               rect(-3.81, 3.81, 3.81, -3.81, .254, 'background')+coil(-1.524, 1)+coil(1.524, -1)+seg((-3.81, 2.54), (-1.524, 2.54))+seg((-3.81, -2.54), (-1.524, -2.54))+seg((3.81, 2.54), (1.524, 2.54))+seg((3.81, -2.54), (1.524, -2.54))+seg((-.254, 2.54), (-.254, -2.54))+seg((.254, 2.54), (.254, -2.54)),
               pin('IN', 1, '-7.62 2.54 0', 3.81)+pin('B1', 2, '7.62 2.54 180', 3.81)+pin('B2', 3, '7.62 -2.54 180', 3.81)+pin('GND', 4, '-7.62 -2.54 0', 3.81))
i = t.index('\t(symbol "LineMatch_AD8318_5GHz8"'); t = t[:i]+new+t[i:]
i = t.index('\t(symbol "C0402_1nF_C0G"'); t = t[:i]+balun+t[i:]

def block(name):
    i = t.index(f'\t(symbol "{name}"\n'); depth = 0; j = i
    while True:
        c = t[j]
        if c == '"':
            j += 1
            while t[j] != '"': j += 2 if t[j] == '\\' else 1
        depth += (c == '(')-(c == ')'); j += 1
        if c == ')' and depth == 0: return i, j
i, j = block('QPL9504'); s = t[i:j]; assert '(number "9"' not in s
for n, kind, label in (('3', 'passive', 'NC/GND'), ('4', 'passive', 'GND'), ('6', 'passive', 'GND'), ('8', 'passive', 'NC/GND'), ('5', 'input', 'Shutdown'), ('7', 'output', 'RFout')):
    s, k = re.subn(rf'\(pin \w+ line((?:(?!\(pin )[\s\S])*?)\(name "[^"]*"((?:(?!\(pin )[\s\S])*?\(number "{n}")', lambda m: f'(pin {kind} line{m[1]}(name "{label}"{m[2]}', s); assert k == 1, n
for a, b in (('"Datasheet" ""', '"Datasheet" "https://www.qorvo.com/products/p/QPL9504"'), ('"1-6GHz,Ultra Low Noise, Flat Gain LNA Datasheet,"', '"Low noise amplifier 0.6-6 GHz, 5 V, 55 mA, with shutdown"')): assert s.count(a) == 1, a; s = s.replace(a, b)
e = s.rindex('\t\t)\n\t\t(embedded_fonts no)'); s = s[:e]+pin('GND', 9, '10.16 -2.54 180', 2.54, 'power_in')+s[e:]; t = t[:i]+s+t[j:]
F.write_bytes((t.replace('\n', '\r\n') if CRLF else t).encode('utf-8')); print('done')
