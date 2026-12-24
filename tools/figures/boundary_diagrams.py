#!/usr/bin/env python3
"""Original path and boundary diagrams for the debug and timing chapters."""
import argparse
from pathlib import Path
from architecture import Drawing, outputs, BLUE, GREEN, INK, ORANGE

NAMES = ['debug-access-path', 'debug-soc-integration', 'interface-timing-budget']


def access_path():
    d = Drawing(NAMES[0], 'Debug access: one entry, three ways into the system',
                'The transport carries requests; the Debug Module decides what reaches the hart or the bus', 610)
    d.box(28, 95, 200, 76, 'GDB', 'symbols, source')
    d.box(262, 95, 200, 76, 'Debug server', 'such as OpenOCD')
    d.box(496, 95, 170, 76, 'Probe', 'host link to JTAG')
    d.box(700, 95, 232, 76, 'JTAG DTM', 'on-chip transport')
    for a, b in [(228, 262), (462, 496), (666, 700)]:
        d.path(f'M{a} 133H{b}')
    d.box(300, 235, 360, 70, 'Debug Module', 'dmcontrol, dmstatus, commands')
    d.path('M816 171V270H660')
    d.text(828, 225, 'DMI', size=18)
    d.box(28, 370, 250, 66, 'Halt / resume', 'run control', color=ORANGE)
    d.box(355, 370, 250, 66, 'Abstract commands', 'registers, small programs')
    d.box(682, 370, 250, 66, 'System Bus Access', 'memory without the hart', color=GREEN)
    d.path('M480 305V370')
    d.path('M400 305V338H153V370', ORANGE, dashed=True)
    d.path('M560 305V338H807V370', GREEN)
    d.box(28, 500, 250, 76, 'RISC-V hart', 'Debug Mode, dpc, dcsr', kind='cpu')
    d.box(355, 500, 250, 76, 'Debug ROM', 'and program buffer', color=GREEN, kind='memory')
    d.box(682, 500, 250, 76, 'SoC interconnect', 'RAM and peripherals', kind='interconnect')
    d.path('M153 436V500', ORANGE, dashed=True)
    d.path('M480 436V500')
    d.path('M355 538H278', GREEN)
    d.path('M807 436V500', GREEN)
    d.save()


def soc_integration():
    d = Drawing(NAMES[1], 'Debug integration for a single-hart SoC',
                'Conceptual execution-based debug • the dashed frame marks the JTAG clock domain', 600)
    d.rect(28, 90, 400, 130, ORANGE, fill='white', dash=True)
    d.text(44, 116, 'TCK domain', size=18)
    d.box(44, 130, 165, 70, 'JTAG pins', 'connector')
    d.box(245, 130, 165, 70, 'JTAG DTM', 'TAP, DMI master')
    d.path('M209 165H245')
    d.box(465, 130, 165, 70, 'DMI CDC', 'crosses clocks')
    d.path('M410 165H465')
    d.box(690, 130, 242, 70, 'Debug Module', 'system clock domain')
    d.path('M630 165H690')
    d.box(28, 300, 250, 90, 'RISC-V hart', 'fetches debug code', 'enters Debug Mode', kind='cpu')
    d.box(355, 300, 250, 90, 'Debug ROM', 'and program buffer', 'mapped for the hart', color=GREEN, kind='memory')
    d.box(682, 300, 250, 90, 'SBA master', 'own ID and', 'address policy', color=GREEN)
    d.path('M720 200V232H110V300', ORANGE, dashed=True)
    d.text(140, 254, 'debug_req', size=18, color=ORANGE)
    d.path('M210 300V272H760V200', ORANGE, dashed=True)
    d.text(330, 264, 'halted, running, havereset', size=18, color=ORANGE)
    d.path('M800 200V285H480V300', GREEN)
    d.path('M860 200V300', GREEN)
    d.path('M355 345H278', GREEN)
    d.box(355, 470, 577, 76, 'SoC interconnect', 'RAM and peripherals; firewall applies to SBA too', kind='interconnect')
    d.path('M807 390V470', GREEN)
    d.path('M153 390V508H355')
    d.text(168, 450, 'fetch, load, store', size=18)
    d.save()


def timing_budget():
    d = Drawing(NAMES[2], 'One clock period, shared across an interface',
                'Constraints tell the block how much of the period is already spent outside it', 520)
    d.rect(330, 90, 300, 180, BLUE, fill='white')
    d.text(480, 116, 'Block under analysis', size=18, anchor='middle')
    d.box(28, 150, 150, 80, 'Launch FF', 'external')
    d.box(782, 150, 150, 80, 'Capture FF', 'external')
    d.box(395, 150, 170, 80, 'Input to', 'output logic')
    d.path('M178 190H395')
    d.text(254, 178, 'package, board', size=18, anchor='middle')
    d.path('M565 190H782')
    d.text(706, 178, 'package, board', size=18, anchor='middle')
    for x in (103, 330, 630, 857):
        d.parts.append(f'<path d="M{x} 275V300" stroke="{INK}" stroke-width="1.5" stroke-dasharray="3 3"/>')
    d.box(103, 305, 227, 76, 'Input delay', 'spent before the port', color=ORANGE)
    d.box(330, 305, 300, 76, 'Block budget', 'what synthesis may use')
    d.box(630, 305, 227, 76, 'Output delay', 'reserved after the port', color=ORANGE)
    d.path('M103 412H857')
    d.text(480, 438, 'one clock period, less uncertainty', size=18, anchor='middle')
    d.note(458, 'Widths are illustrative. Real values come from the external device and the board.')
    d.save()


for draw in (access_path, soc_integration, timing_budget):
    draw()


def main():
    folder = Path(__file__).resolve().parents[2]/'figures'
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    for name in NAMES:
        target, data = folder/(name+'.svg'), outputs[name+'.svg']
        if args.check:
            if not target.is_file() or target.read_bytes() != data:
                raise ValueError('Stale figure: '+str(target))
        else:
            target.write_bytes(data)
    print('CHECKED' if args.check else 'GENERATED', ', '.join(NAMES))


if __name__ == '__main__':
    main()
