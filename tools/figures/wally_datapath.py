#!/usr/bin/env python3
"""Original stage-by-stage view of Wally's integer datapath with synchronous memories.

Structure and names were read from the CORE-V Wally RTL at revision 3b30ba6
(src/ifu/ifu.sv, src/ifu/irom.sv, src/lsu/dtim.sv, src/ieu/datapath.sv, src/ieu/controller.sv, src/lsu/lsu.sv,
src/hazard/hazard.sv), for the case without branch prediction, compressed
instructions, caches, translation, CSRs, multiply/divide or floating point.
The layout is this book's own: time runs down the page, and a synchronous
memory straddles the clock edge that samples its address.
"""
import argparse
from pathlib import Path
from architecture import Drawing, outputs, BLUE, GREEN, INK, ORANGE

NAME = 'wally-datapath-stages'
LEFT, RIGHT = 130, 786          # extent of the stage registers
REDIRECT, WRITEBACK, FORWARD = 44, 70, 96   # feedback lanes, outermost first

d = Drawing(NAME, 'Five stages, two synchronous memories',
            'Time runs down the page • each bar is one clock edge • a dot joins wires, a plain crossing does not', 1370)


def dot(x, y, color=BLUE):
    d.parts.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{color}"/>')


def edge(y, stage, *names):
    """A stage register: names are (x, text) pairs."""
    d.parts.append(f'<rect x="{LEFT}" y="{y}" width="{RIGHT-LEFT}" height="28" fill="{INK}"/>')
    d.text(LEFT+8, y+21, stage, size=19, bold=True, color='white')
    for x, name in names:
        d.text(x, y+21, name, size=18, anchor='middle', color='white')


def band(y, h, name, middle=None):
    d.parts.append(f'<rect x="{LEFT}" y="{y}" width="{RIGHT-LEFT}" height="{h}" fill="#f7f9fa"/>')
    x, middle = 806, middle or y+h/2
    d.parts.append(f'<text x="{x}" y="{middle}" font-size="18" font-weight="bold" text-anchor="middle" '
                   f'fill="{INK}" transform="rotate(-90 {x} {middle})">{name}</text>')


F, D, E, M, W = 192, 344, 532, 906, 1106
band(F+28, D-F-28, 'FETCH')
band(D+28, E-D-28, 'DECODE', D+78)
band(E+28, M-E-28, 'EXECUTE')
band(M+28, W-M-28, 'MEMORY')
band(W+28, 126, 'WRITEBACK', W+96)

# Next PC and fetch. Both the PC register and the ROM sample PCNextF.
d.box(150, 92, 190, 66, 'Next PC', 'PCSrcE selects')
edge(F, 'F', (245, 'PCF'))
d.path(f'M245 158V{F}')
d.path(f'M245 176H560V{F}')
dot(245, 176)
d.text(400, 168, 'PCNextF', size=18, anchor='middle')
d.box(440, F, 240, 112, 'IROM', 'address in at this edge', 'instruction out after it', color=GREEN, kind='memory')
d.path(f'M245 {F+28}V{F+56}')
d.path(f'M245 {F+40}H390V{D}')
dot(245, F+40)
d.box(150, F+56, 190, 40, 'PCF + 4')
d.path(f'M150 {F+76}H112V142H150')
d.text(122, F+118, 'PCPlus4F', size=18)
d.path(f'M560 {F+112}V{D}', GREEN)
d.text(572, D-12, 'InstrF', size=18)

# Decode.
edge(D, 'D', (390, 'PCD'), (560, 'InstrD'))
d.path(f'M560 {D+28}V{D+44}H245V{D+66}')
d.path(f'M480 {D+44}V{D+66}')
d.path(f'M560 {D+44}H690V{D+66}')
dot(480, D+44)
dot(560, D+44)
d.box(150, D+66, 190, 84, 'Register file', 'read Rs1D, Rs2D', 'write RdW')
d.box(410, D+66, 140, 84, 'Extend', 'ImmExtD')
d.box(580, D+66, 200, 84, 'Controller', 'fields to controls', 'load-use check', color=ORANGE)
d.path(f'M390 {D+28}V{E}')
d.path(f'M185 {D+150}V{E}')
d.path(f'M285 {D+150}V{E}')
d.path(f'M480 {D+150}V{E}')
d.path(f'M680 {D+150}V{E}', ORANGE, dashed=True)

# Execute: forwarding, comparison, operand selection, ALU, result selection.
edge(E, 'E', (185, 'R1E'), (285, 'R2E'), (390, 'PCE'), (480, 'ImmExtE'), (680, 'controls, RdE'))
wb, fw = E+50, E+66
d.path(f'M{WRITEBACK} {wb}H315V{E+92}')
d.path(f'M215 {wb}V{E+92}')
d.path(f'M235 {fw}V{E+92}')
dot(215, wb)
dot(235, fw)
d.path(f'M175 {E+28}V{E+92}')
d.path(f'M275 {E+28}V{E+92}')
d.box(150, E+92, 95, 62, 'Fwd A', 'select')
d.box(260, E+92, 95, 62, 'Fwd B', 'select')
a, b = E+172, E+188
d.path(f'M197 {E+154}V{E+212}')
d.path(f'M197 {a}H370V{E+212}')
dot(197, a)
d.path(f'M285 {E+154}V{M}')
d.path(f'M285 {b}H465V{E+212}')
d.path(f'M285 {b}H222V{E+212}')
dot(285, b)
d.path(f'M390 {E+28}V{E+212}')
d.path(f'M390 {E+84}H590V{E+118}')
dot(390, E+84)
d.box(515, E+118, 150, 40, 'PCE + 4')
d.path(f'M590 {E+158}V{E+288}')
d.text(600, E+184, 'PCLinkE', size=18)
d.path(f'M490 {E+28}V{E+212}')
d.path(f'M490 {E+60}H740V{E+288}')
dot(490, E+60)
d.box(150, E+212, 112, 58, 'Compare', 'FlagsE')
d.box(330, E+212, 90, 58, 'Src A', 'select')
d.box(440, E+212, 90, 58, 'Src B', 'select')
d.box(330, E+288, 200, 52, 'ALU')
d.path(f'M375 {E+270}V{E+288}')
d.path(f'M485 {E+270}V{E+288}')
d.box(575, E+288, 205, 52, 'Result select')
d.path(f'M530 {E+314}H575')
d.path(f'M680 {E+340}V{M}')
d.path(f'M430 {E+340}V{M}')
d.path(f'M400 {E+340}V{E+356}H{REDIRECT}V108H150')
d.text(150, E+350, 'IEUAdrE', size=18)
# The branch decision steers Next PC and flushes the younger instructions.
d.path(f'M150 {E+241}H22V125H150', ORANGE, dashed=True)

# Memory. Loads use the Execute address; stores use the Memory address.
edge(M, 'M', (285, 'WriteDataM'), (392, 'IEUAdrM'), (700, 'IEUResultM'))
d.box(450, M, 170, 112, 'DTIM', 'load: IEUAdrE', 'store: IEUAdrM', color=GREEN, kind='memory')
d.path(f'M430 {E+356}H535V{M}')
dot(430, E+356)
d.path(f'M392 {M+28}V{M+52}H450')
d.path(f'M285 {M+28}V{M+78}H450')
d.box(450, M+134, 170, 38, 'Load extend', color=GREEN)
d.path(f'M535 {M+112}V{M+134}', GREEN)
d.path(f'M535 {M+172}V{W}', GREEN)
d.path(f'M700 {M+28}V{W}')
d.path(f'M700 {M+184}H{FORWARD}V{fw}H335V{E+92}')
dot(700, M+184)
d.text(140, M+176, 'IEUResultM forwarding', size=18)

# Writeback.
edge(W, 'W', (535, 'ReadDataW'), (700, 'IFResultW'))
d.box(480, W+50, 270, 56, 'Result select', 'ResultSrcW selects')
d.path(f'M535 {W+28}V{W+50}')
d.path(f'M700 {W+28}V{W+50}')
d.path(f'M480 {W+78}H{WRITEBACK}V{D+108}H150')
dot(WRITEBACK, wb)
d.text(140, W+70, 'ResultW: register file and forwarding', size=18)

# Hazard unit: one column, one arrow per clock edge.
d.rect(826, F-22, 108, W-F+76, ORANGE)
d.text(880, F+4, 'Hazard', size=20, bold=True, anchor='middle')
for y, stage in [(F, 'F'), (D, 'D'), (E, 'E'), (M, 'M'), (W, 'W')]:
    d.path(f'M826 {y+14}H{RIGHT}', ORANGE, dashed=True)
    lines = ['Stall'+stage] + (['Flush'+stage] if stage != 'F' else [])
    for i, line in enumerate(lines):
        d.text(880, y+(32 if stage == 'F' else 12)+24*i, line, size=18, anchor='middle')
d.path(f'M780 {D+138}H826', ORANGE, dashed=True)
d.text(880, D+144, 'LoadStallD', size=16, anchor='middle')

d.note(1278, 'Blue: data and addresses. Green: memory data. Orange dashed: control.',
       'Omitted: prediction, compressed code, caches, translation, traps, CSRs, MDU, FPU.')
d.save()


def main():
    target = Path(__file__).resolve().parents[2]/'figures'/(NAME+'.svg')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    data = outputs[NAME+'.svg']
    if args.check:
        if not target.is_file() or target.read_bytes() != data:
            raise ValueError('Stale figure: '+str(target))
    else:
        target.write_bytes(data)
    print('CHECKED' if args.check else 'GENERATED', target.name)


if __name__ == '__main__':
    main()
