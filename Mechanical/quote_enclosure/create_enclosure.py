"""Simplified CNC quote enclosure; dimensions in millimetres.

Run with the Python bundled with FreeCAD (FreeCAD and Part required).
"""
from pathlib import Path
import json
import math
import FreeCAD as App
import Part

OUT = Path(__file__).resolve().parent
length, width, height = 130.0, 95.0, 20.0
wall, floor, corner_radius = 2.0, 2.0, 3.0

outer = Part.makeBox(length, width, height)
# Round the four vertical pocket edges to permit ordinary end milling.
pocket = Part.makeBox(length - 2 * wall, width - 2 * wall, height,
                      App.Vector(wall, wall, floor))
vertical_edges = [edge for edge in pocket.Edges
                  if edge.BoundBox.ZLength > height - 0.001]
pocket = pocket.makeFillet(corner_radius, vertical_edges)
shape = outer.cut(pocket).removeSplitter()
assert shape.isValid() and len(shape.Solids) == 1
expected_volume = length * width * height - (
    (length - 2 * wall) * (width - 2 * wall)
    - (4 - math.pi) * corner_radius ** 2) * (height - floor)
assert abs(shape.Volume - expected_volume) < 1e-5

doc = App.newDocument('QuoteEnclosure')
obj = doc.addObject('PartDesign::Feature', 'Enclosure')
obj.Label = '130 x 95 x 20 mm enclosure - 2 mm walls and floor'
obj.Shape = shape
doc.recompute()
stem = 'enclosure_130x95x20_wall2_floor2_R3'
doc.saveAs(str(OUT / (stem + '.FCStd')))
shape.exportStep(str(OUT / (stem + '.step')))

check = Part.Shape()
check.read(str(OUT / (stem + '.step')))
assert check.isValid() and len(check.Solids) == 1
assert abs(check.Volume - expected_volume) < 1e-4
bounds = check.BoundBox
assert all(abs(a - b) < 1e-6 for a, b in zip(
    (bounds.XLength, bounds.YLength, bounds.ZLength), (length, width, height)))
report = {
    'units': 'mm', 'outer_dimensions': [length, width, height],
    'wall_thickness': wall, 'floor_thickness': floor,
    'pocket_bounding_dimensions': [length - 2 * wall, width - 2 * wall, height - floor],
    'pocket_vertical_corner_radius': corner_radius,
    'volume_mm3': check.Volume, 'step_valid': check.isValid(),
    'solid_count': len(check.Solids),
    'purpose': 'Simplified open-top enclosure for preliminary CNC quotation; no lid, holes or partitions.'
}
(OUT / 'dimensions.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
