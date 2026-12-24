#!/usr/bin/env python3
"""Draw the Lab 26 layout from the cell positions that OpenROAD reported."""
import argparse
import csv
import json
import re
from architecture import Drawing, FIG, ROOT, outputs, BLUE, GREEN, INK, ORANGE

REF = ROOT/'labs/26-rtl-to-layout/reference'
SCALE, LEFT, TOP = 25.5, 28, 88


def layout():
    layout_data = json.loads((REF/'final-layout.json').read_text())
    side = json.loads((REF/'gds.json').read_text())['width_um']
    cells = [r for r in csv.DictReader((REF/'final-cells.csv').open())]
    points = (REF/'critical-path-pins.txt').read_text().split()
    logic = [r for r in cells if r['cell'] not in ['TAPCELL_X1', 'FILLCELL_X1']]
    assert len(logic) == layout_data['cells']
    xs = [float(r['x_um']) for r in cells] + [float(r['x_um'])+float(r['width_um']) for r in cells]
    ys = [float(r['y_um']) for r in cells] + [float(r['y_um'])+float(r['height_um']) for r in cells]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)

    def place(x, y):
        return LEFT+(x-x0)*SCALE, TOP+(y1-y)*SCALE

    d = Drawing('accumulator-layout', 'The accumulator, as placed and routed',
                f'Real cell positions, wires omitted • {len(logic)} working cells in {x1-x0:.1f} × {y1-y0:.1f} µm', 690)
    d.parts.append('<defs><pattern id="stripes" width="6" height="6" patternUnits="userSpaceOnUse">'
                   f'<path d="M0 6L6 0" stroke="{GREEN}" stroke-width="2"/></pattern></defs>')
    styles = {'register': (BLUE, BLUE), 'clock': ('url(#stripes)', GREEN), 'buffer': ('white', ORANGE), 'logic': ('#dfe7ed', '#8a9aa6')}

    def shape(x, y, w, h, kind):
        fill, stroke = styles[kind]
        d.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{4 if kind == "buffer" else 1}"/>')

    row = 1.4*SCALE
    for i in range(round((y1-y0)/1.4)+1):
        d.parts.append(f'<path d="M{LEFT} {TOP+i*row:.1f}H{LEFT+(x1-x0)*SCALE:.1f}" stroke="#c3ccd3" stroke-width="1"/>')
    counts, centre = {k: 0 for k in styles}, {}
    for r in logic:
        kind = ('register' if r['cell'].startswith('DFF') else 'clock' if r['instance'].startswith('clkbuf')
                else 'buffer' if re.match(r'hold\d|max_cap', r['instance']) else 'logic')
        counts[kind] += 1
        w, h = float(r['width_um']), float(r['height_um'])
        x, y = place(float(r['x_um']), float(r['y_um'])+h)
        shape(x+0.5, y+2, w*SCALE-1, h*SCALE-4, kind)
        centre[r['instance']] = (x+w*SCALE/2, y+h*SCALE/2)
    path = []
    for pin in points[1:]:
        c = centre[pin.rsplit('/', 1)[0]]
        if not path or path[-1] != c:
            path.append(c)
    line = 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x, y in path)
    d.parts.append(f'<path d="{line}" fill="none" stroke="white" stroke-width="7" stroke-linejoin="round"/>')
    d.parts.append(f'<path d="{line}" fill="none" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
    for x, y in path:
        d.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="white" stroke="{INK}" stroke-width="2"/>')
    for (x, y), name in [(path[0], '1'), (path[-1], '2')]:
        d.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="14" fill="white" stroke="{INK}" stroke-width="3"/>')
        d.text(round(x, 1), round(y+6.5, 1), name, size=18, bold=True, anchor='middle')
    kx = 640
    for y, kind, title, detail in [
            (100, 'register', f'{counts["register"]} registers', 'Sum, Valid, Overflow'),
            (170, 'logic', f'{counts["logic"]} logic gates', 'the adder and its control'),
            (240, 'clock', f'{counts["clock"]} clock buffers', 'bring Clk to the registers'),
            (310, 'buffer', f'{counts["buffer"]} added buffers', 'mostly for hold')]:
        shape(kx, y, 40, 32, kind)
        d.text(kx+54, y+14, title, size=20, bold=True)
        d.text(kx+54, y+38, detail, size=18)
    d.parts.append(f'<path d="M{kx} 398H{kx+40}" stroke="{INK}" stroke-width="3"/><circle cx="{kx+20}" cy="398" r="4.5" fill="white" stroke="{INK}" stroke-width="2"/>')
    d.text(kx+54, 394, 'Longest path', size=20, bold=True)
    d.text(kx+54, 418, '1  first gate after A[1]', size=18)
    d.text(kx+54, 442, '2  Overflow register', size=18)
    d.text(kx, 500, 'Empty space holds body', size=18)
    d.text(kx, 524, 'ties, which connect the', size=18)
    d.text(kx, 548, 'silicon to the supplies.', size=18)
    bar = TOP+(y1-y0)*SCALE+26
    d.parts.append(f'<path d="M{LEFT} {bar-6}V{bar+6}M{LEFT} {bar}H{LEFT+5*SCALE}M{LEFT+5*SCALE} {bar-6}V{bar+6}" stroke="{INK}" stroke-width="2"/>')
    d.text(LEFT+5*SCALE+12, bar+6, '5 µm', size=18)
    d.height = round(bar+24)
    d.save()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    layout()
    for name, data in outputs.items():
        if args.check:
            if not (FIG/name).is_file() or (FIG/name).read_bytes() != data:
                raise SystemExit(f'Regenerate {name}')
        else:
            (FIG/name).write_bytes(data)
    print('PASS accumulator layout figure')


if __name__ == '__main__':
    main()
