"""Input match of the AD8318 at 5.8 GHz made of copper lines only: a line and two open stubs as one library part.
python library_line_match.py LIBRARY_FOLDER      KiCad closed. Writes the symbol LineMatch_AD8318_5GHz8 and its footprint.
Lengths from the EMerge simulation in Frontend/emerge/detector_match. Footprint origin = centre of the AD8318 pin 14 pad."""
import sys
from pathlib import Path
LIB = Path(sys.argv[1]); LINE, STUB, W, NOPOUR = 3.9, 1.9, .37, .5
PIN = 1.075                                    # length of the AD8318 pad; pads 1 and 2 keep the drawn copper 0.25 mm away from the neighbours' pads
CAP_GAP, CAP_L, CAP_W, PITCH = .30, .56, .62, 1.0   # free track between stub and capacitor pad; JLCPCB C_0402
N, FN = 'LineMatch_AD8318_5GHz8', f'LineMatch_AD8318_5GHz8_L{LINE}mm'
h = W/2; end = LINE+h+CAP_GAP; xc = end+CAP_L/2+PITCH/2; p1 = .85; p2 = CAP_GAP+CAP_L/2; dam, dam2 = .15, .19   # pad 2 reaches the middle of the capacitor pad, so KiCad connects them
xy = lambda *p: ' '.join(f'(xy {round(x, 4)} {round(y, 4)})' for x, y in p)
def cross(x0, x1, m, s):                       # line from x0 to x1 and both stubs, m wider on each side, stubs longer by s
    a, l, r, y = h+m, LINE-h-m, LINE+h+m, STUB+s
    return xy((x0, -a), (l, -a), (l, -y), (r, -y), (r, -a), (x1, -a), (x1, a), (r, a), (r, y), (l, y), (l, a), (x0, a))
(LIB/'FunRad.pretty'/f'{FN}.kicad_mod').write_text(f'''(footprint "{FN}"
  (version 20240108)
  (generator "konnect")
  (layer "F.Cu")
  (descr "Input match of the AD8318 for 5.8 GHz on FR-4, 0.21 mm above a closed L2 ground. Copper only. 50 ohm line, 0.37 mm wide, {LINE} mm from the centre of the pin 14 pad to the middle of two open stubs of {STUB} mm. Put the footprint origin on the centre of the pin 14 pad. Pad 1: AD8318. Pad 2: 3.3 pF 0402 series capacitor (DC block), first pad {CAP_GAP} mm behind the stubs, see F.Fab. No solder mask on the lines, only a narrow strip at each end stops the solder. Keep other tracks and parts 0.6 mm away, also the capacitor of pin 15; only the chip pads are closer. Rule area: no copper pour on F.Cu beside the lines.")
  (attr exclude_from_pos_files exclude_from_bom allow_soldermask_bridges)
  (net_tie_pad_groups "1,2")
  (tags "RF match open stub 5.8GHz net-tie AD8318")
  (fp_poly (pts {cross(p1-.05, LINE+h+.03, 0, 0)}) (stroke (width 0) (type solid)) (fill solid) (layer "F.Cu"))
  (fp_poly (pts {cross(PIN/2+dam, end-dam2, .05, .05)}) (stroke (width 0) (type solid)) (fill solid) (layer "F.Mask"))
  (pad "1" smd rect (at {round(p1/2, 4)} 0) (size {round(p1, 4)} {W}) (layers "F.Cu"))
  (pad "2" smd rect (at {round(LINE+h+p2/2, 4)} 0) (size {round(p2, 4)} {W}) (layers "F.Cu"))
  (fp_poly (pts {cross(.85, LINE+h+.15, .1, .1)}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))
  (fp_rect (start {round(xc-.5, 4)} -0.25) (end {round(xc+.5, 4)} 0.25) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))
  (fp_text user "3.3pF" (at {round(xc, 4)} 0.8 0) (layer "F.Fab") (effects (font (size 0.5 0.5) (thickness 0.08))))
  (fp_text reference "REF**" (at 2.1 -1.3 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (fp_text value "{FN}" (at 2.6 3.4 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
  (zone (net 0) (net_name "") (layer "F.Cu") (name "Line match, no pour") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25)
    (keepout (tracks allowed) (vias allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))
    (polygon (pts {cross(PIN/2, end, NOPOUR, NOPOUR)})))
)
''', encoding='utf-8', newline='\n')

F = LIB/'FunRad.kicad_sym'; raw = F.read_bytes(); CRLF = b'\r\n' in raw; t = raw.decode('utf-8').replace('\r\n', '\n'); assert f'(symbol "{N}"' not in t
font = lambda n, left=False: f'{n}(effects\n{n}\t(font\n{n}\t\t(size 1.27 1.27)\n{n}\t)\n'+(f'{n}\t(justify left)\n' if left else '')+f'{n})\n'
def prop(name, value, at='0 0 0', show=False):
    return f'\t\t(property "{name}" "{value}"\n\t\t\t(at {at})\n\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no)\n'+('' if show else '\t\t\t(hide yes)\n')+font('\t\t\t')+'\t\t)\n'
def pin(name, number, at):
    return f'\t\t\t(pin passive line\n\t\t\t\t(at {at})\n\t\t\t\t(length 1.27)\n\t\t\t\t(name "{name}"\n'+font('\t'*5)+f'\t\t\t\t)\n\t\t\t\t(number "{number}"\n'+font('\t'*5)+'\t\t\t\t)\n\t\t\t)\n'
bar = lambda x0, y0, x1, y1: f'\t\t\t(rectangle\n\t\t\t\t(start {x0} {y0})\n\t\t\t\t(end {x1} {y1})\n\t\t\t\t(stroke\n\t\t\t\t\t(width 0)\n\t\t\t\t\t(type default)\n\t\t\t\t)\n\t\t\t\t(fill\n\t\t\t\t\t(type outline)\n\t\t\t\t)\n\t\t\t)\n'
new = (f'\t(symbol "{N}"\n\t\t(pin_names\n\t\t\t(offset 0)\n\t\t\t(hide yes)\n\t\t)\n\t\t(exclude_from_sim no)\n\t\t(in_bom no)\n\t\t(on_board yes)\n\t\t(in_pos_files no)\n\t\t(duplicate_pin_numbers_are_jumpers no)\n'
       + prop('Reference', 'TL', '0 3.81 0', True)+prop('Value', 'Line match', '0 -2.54 0', True)+prop('Footprint', f'Frontend:{FN}')+prop('Datasheet', '')
       + prop('Description', f'Input match of the AD8318 for 5.8 GHz: {LINE} mm line and two open stubs of {STUB} mm. Pin 1 to the AD8318 (INHI), pin 2 to a 3.3 pF series capacitor. Copper only, nothing to solder')
       + f'\t\t(symbol "{N}_0_1"\n'+bar(-2.54, .381, 2.54, -.381)+bar(-1.651, 1.524, -.889, -1.524)+'\t\t)\n'
       + f'\t\t(symbol "{N}_1_1"\n'+pin('IC', '1', '3.81 0 180')+pin('Line', '2', '-3.81 0 0')+'\t\t)\n\t\t(embedded_fonts no)\n\t)\n')
i = t.index('\t(symbol "THS4551'); t = t[:i]+new+t[i:]
F.write_bytes((t.replace('\n', '\r\n') if CRLF else t).encode('utf-8')); print('done')
