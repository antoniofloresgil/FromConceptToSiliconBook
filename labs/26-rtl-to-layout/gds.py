"""KLayout: put the real cell geometry into the routed layout and write GDSII.

It also writes two damaged copies. The checks must reject both of them.
"""
import json
from pathlib import Path
import pya

out = Path(out)  # Supplied by KLayout -rd.
platform = Path('/OpenROAD-flow-scripts/flow/platforms/nangate45')
TOP = 'accumulator'
technology = pya.Technology()
technology.load(str(platform/'FreePDK45.lyt'))
options = technology.load_layout_options
options.lefdef_config.lef_files = [str(platform/'lef/NangateOpenCellLibrary.tech.lef'),
                                   str(platform/'lef/NangateOpenCellLibrary.macro.mod.lef')]
layout = pya.Layout()
layout.read(str(out/'final.def'), options)
for cell in layout.each_cell():
    if cell.name != TOP and not cell.name.startswith('VIA_') and not cell.name.endswith('_DEF_FILL'):
        cell.clear()
layout.read(str(platform/'gds/NangateOpenCellLibrary.gds'))
final = pya.Layout()
final.dbu = layout.dbu
final.create_cell(TOP).copy_tree(layout.cell(TOP))
empty = [cell.name for cell in final.each_cell() if cell.is_empty()]
if empty:
    raise RuntimeError('Cells without geometry: '+str(empty))
final.write(str(out/'accumulator.gds'))


def reopen():
    copy = pya.Layout()
    copy.read(str(out/'accumulator.gds'))
    if len(copy.top_cells()) != 1 or copy.top_cell().name != TOP:
        raise RuntimeError('Unexpected GDS hierarchy')
    return copy, copy.top_cell()


# The LVS recipe reads transistors from the implant layers. Only the body tie
# may have active area without implant; stop if any other cell does.
check, top = reopen()
for cell in check.each_cell():
    region = {n: pya.Region(cell.shapes(check.layer(n, 0))) for n in [1, 4, 5, 6, 7, 8]}
    if cell.name != 'TAPCELL_X1' and not (region[1]-(region[4] | region[5])).is_empty():
        raise RuntimeError('Active area without implant in '+cell.name)
    if any(not region[n].is_empty() for n in [6, 7, 8]):
        raise RuntimeError('Unexpected threshold-voltage marker in '+cell.name)
box = top.bbox()
(out/'gds.json').write_text(json.dumps({
    'top': TOP, 'cells': check.cells(), 'dbu_um': check.dbu,
    'width_um': box.width()*check.dbu, 'height_um': box.height()*check.dbu}, indent=2)+'\n')

# Damage 1: a strip of metal 2 only 1 nm wide.
top.shapes(check.layer(13, 0)).insert(pya.Box(-10000, -10000, -9990, 0))
check.write(str(out/'bad-drc.gds'))

# Damage 2: metal 1 joining the two supply rails across one inverter.
bad, top = reopen()
for inst in top.each_inst():
    if inst.cell.name.startswith('INV_X'):
        metal1 = bad.layer(11, 0)
        rails = {s.text.string: inst.trans*pya.Point(s.text.trans.disp.x, s.text.trans.disp.y)
                 for s in inst.cell.shapes(metal1).each() if s.is_text()}
        a, b = rails['VDD'], rails['VSS']
        top.shapes(metal1).insert(pya.Box(min(a.x, b.x)-100, min(a.y, b.y)-100,
                                          max(a.x, b.x)+100, max(a.y, b.y)+100))
        break
else:
    raise RuntimeError('No inverter available for the supply-short control')
bad.write(str(out/'bad-lvs.gds'))
print('PASS GDS written and read back')
