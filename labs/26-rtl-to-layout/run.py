#!/usr/bin/env python3
"""From 28 lines of SystemVerilog to a checked layout. Run in the ORFS image."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIB = Path('/OpenROAD-flow-scripts/flow/platforms/nangate45')
LIBERTY = LIB/'lib/NangateOpenCellLibrary_typical.lib'
RTL = ROOT/'labs/07-implementation/rtl/accumulator.sv'
LVS = ROOT/'labs/22-layout-verification/lvs.lvs'
RECIPES = [RTL, LVS, *(HERE/n for n in ['run.py', 'tb_accumulator.sv', 'constraints.sdc', 'flow.tcl',
                                        'power.tcl', 'images.tcl', 'gds.py', 'ports.py'])]
TECHNOLOGY = [LIBERTY, LIB/'lef/NangateOpenCellLibrary.tech.lef', LIB/'lef/NangateOpenCellLibrary.macro.mod.lef',
              LIB/'cdl/NangateOpenCellLibrary.cdl', LIB/'gds/NangateOpenCellLibrary.gds',
              LIB/'drc/FreePDK45.lydrc', LIB/'rcx_patterns.rules', LIB/'setRC.tcl', LIB/'make_tracks.tcl']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def drc_count(path):
    tree = ET.parse(path).getroot()
    return {'rules': len(tree.findall('.//categories/category')), 'violations': len(tree.findall('.//items/item'))}


def power(path):
    """Watts in the report, microwatts in the result."""
    text = path.read_text()
    total = re.search(r'^Total\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)', text, re.M)
    if 'Watts' not in text or total is None:
        raise ValueError('Unknown power report: '+path.name)
    return {name: round(float(v)*1e6, 3) for name, v in zip(['internal', 'switching', 'leakage', 'total'], total.groups())}


def gather(out):
    """Every number quoted in the book, read back from the tool reports."""
    load = lambda name: json.loads((out/name).read_text())
    area = re.search(r"Chip area for module '\\accumulator': ([\d.]+)", (out/'synthesis.txt').read_text())
    cells = re.search(r'^\s*(\d+)\s+[\d.E+]+\s+cells$', (out/'synthesis.txt').read_text(), re.M)
    stages = {s: {**load(s+'-timing.json'), 'violated_limits': (out/(s+'-limits.rpt')).read_text().count('(VIOLATED)')}
              for s in ['placed', 'cts', 'repaired', 'final']}
    result = {
        'simulation': {n: 'PASS accumulator' in (out/f'simulate-{n}.txt').read_text() for n in ['rtl', 'gates']},
        'synthesis': {'cells': int(cells.group(1)), 'cell_area_um2': float(area.group(1))},
        'stages': stages, 'layout': load('final-layout.json'), 'gds': load('gds.json'),
        'min_period': (out/'final-min-period.rpt').read_text().strip(),
        'unconstrained_report': (out/'final-constraints.rpt').read_text().strip(),
        'equivalence': {n: list(map(int, re.search(r'(\d+) are proven and (\d+) are unproven', (out/f).read_text()).groups()))
                        for n, f in [('proven_unproven', 'equivalence.txt'), ('altered', 'altered-equivalence.txt')]},
        'router_report_bytes': (out/'route-drc.rpt').stat().st_size,
        'drc': drc_count(out/'drc.lyrdb'), 'lvs': load('lvs.json'),
        'ports': {k: load('ports.json')[k] for k in ['match', 'ports']},
        'controls': {'narrow_metal': drc_count(out/'bad-drc.lyrdb'), 'supply_short_match': load('bad-lvs.json')['match']},
        'activity': {k: int(n) for k, n in re.findall(r'^(vcd|unannotated)\s+(\d+)', (out/'power-annotation.rpt').read_text(), re.M)},
        'power_uw': {n: power(out/f'power-{n}.rpt') for n in ['assumed', 'simulated']},
    }
    final = stages['final']
    result['checks'] = {
        'RTL and routed gates pass the same test': all(result['simulation'].values()),
        'routed gates equivalent to the RTL': result['equivalence']['proven_unproven'] == [18, 0],
        'altered gates rejected': result['equivalence']['altered'][1] > 0,
        'setup met': final['setup_ns'] >= 0, 'hold met': final['hold_ns'] >= 0,
        'no slew, load or fanout violation': final['violated_limits'] == 0,
        'no unconstrained path': not result['unconstrained_report'],
        'no open power pin': result['layout']['open_power_pins'] == 0,
        'router reports nothing': result['router_report_bytes'] == 0,
        'DRC clean': result['drc']['rules'] > 100 and result['drc']['violations'] == 0,
        'LVS match': bool(result['lvs']['match']) and sum(result['lvs']['layout']['devices'].values()) > 500,
        'port names agree': result['ports']['match'],
        'damaged layouts rejected': result['controls']['narrow_metal']['violations'] > 0
                                    and not result['controls']['supply_short_match'],
        'simulated activity reached the netlist': result['activity'].get('vcd', 0) > 10*result['activity']['unannotated'],
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', default='labs/build/rtl-to-layout')
    parser.add_argument('--period', type=float, default=1.0, help='requested clock period in ns')
    args = parser.parse_args()
    if not 0.5 <= args.period <= 20:
        parser.error('Choose a period from 0.5 to 20 ns')
    out = (ROOT/args.output_dir).resolve()
    if not out.is_relative_to(ROOT/'labs/build') or out.exists():
        raise SystemExit('Choose a new directory inside labs/build')
    out.mkdir(parents=True)
    report = {'status': 'running', 'period_ns': args.period, 'image': os.environ.get('LAB_IMAGE', 'unrecorded'), 'tools': {}, 'commands': [],
              'recipes': {p.relative_to(ROOT).as_posix(): sha(p) for p in RECIPES},
              'technology': {p.relative_to(LIB).as_posix(): sha(p) for p in TECHNOLOGY}}
    environment = {**os.environ, 'LAB_OUT': str(out), 'LAB_SDC': str(HERE/'constraints.sdc'), 'LAB_PERIOD': str(args.period),
                   'QT_QPA_PLATFORM': 'offscreen'}

    def save():
        (out/'report.json').write_text(json.dumps(report, indent=2)+'\n')

    def run(name, *argv, cwd=out, expected=0):
        item = {'name': name, 'argv': [str(a) for a in argv]}
        report['commands'].append(item)
        started = time.monotonic()
        with (out/(name+'.txt')).open('w') as log:
            item['exit_code'] = subprocess.run(item['argv'], cwd=cwd, env=environment, stdout=log,
                                               stderr=subprocess.STDOUT, timeout=900).returncode
        item['seconds'] = round(time.monotonic()-started, 1)
        save()
        if item['exit_code'] != expected or '[ERROR ' in (out/(name+'.txt')).read_text():
            raise SystemExit(f'{name} failed; read {out/(name+".txt")}')
        print(f'{item["seconds"]:6.1f} s  {name}', flush=True)

    def simulate(name, *sources):
        folder = out/name
        folder.mkdir()
        run(f'compile-{name}', 'verilator', '--binary', '--timing', '--trace', '--trace-underscore', '-Wno-fatal', '--top-module',
            'tb_accumulator', '-Mdir', folder/'obj', '-o', 'simulation', *sources, HERE/'tb_accumulator.sv')
        run(f'simulate-{name}', folder/'obj/simulation', f'+PERIOD={args.period}', cwd=folder)

    def equivalence(name, netlist, expected=0):
        # All 18 registers are outputs, so matching outputs also match the state.
        # Inner names are hidden: timing repair may swap or duplicate gates.
        side = ('hierarchy -check -top accumulator; flatten; proc; opt; select -set inner w:* x:* %d; '
                'rename -hide @inner; select -clear; rename accumulator {0}; design -stash {0}; ')
        run(name, 'yosys', '-Q', '-T', '-p', f'read_verilog -sv {RTL}; '+side.format('gold') +
            f'read_liberty -ignore_miss_func {LIBERTY}; read_verilog {netlist}; '+side.format('gate') +
            'design -copy-from gold -as gold gold; design -copy-from gate -as gate gate; equiv_make gold gate equiv; '
            'hierarchy -top equiv; equiv_simple; equiv_induct -seq 5; equiv_status -assert', expected=expected)

    def lvs(name, gds):
        run(name, 'klayout', '-b', '-rd', f'in_gds={gds}', '-rd', f'cdl_file={out}/reference.cdl',
            '-rd', f'report_file={out}/{name}.lvsdb', '-rd', f'l2n_file={out}/{name}.l2n',
            '-rd', f'extracted_file={out}/{name}.cir', '-rd', f'summary_file={out}/{name}.json', '-r', LVS)

    try:
        for tool, flag in [('yosys', '-V'), ('verilator', '--version'), ('openroad', '-version'), ('klayout', '-v')]:
            report['tools'][tool] = subprocess.check_output([tool, flag], text=True).splitlines()[0].strip()
        simulate('rtl', RTL)
        run('synthesis', 'yosys', '-Q', '-T', '-p',
            f'read_verilog -sv {RTL}; synth -top accumulator; dfflibmap -liberty {LIBERTY}; abc -liberty {LIBERTY}; '
            f'read_liberty -lib {LIBERTY}; clean; check -assert; stat -liberty {LIBERTY}; write_verilog -noattr -noexpr mapped.v')
        run('implementation', 'openroad', '-no_init', '-exit', '-threads', '4', HERE/'flow.tcl')
        equivalence('equivalence', 'final.v')
        # Control: the first three-input AND becomes a NAND. The proof must now fail.
        gates = (out/'final.v').read_text()
        (out/'altered.v').write_text(re.sub(r'\bAND3_X(\d) ', r'NAND3_X\1 ', gates, count=1))
        equivalence('altered-equivalence', 'altered.v', expected=1)
        # Functional cell models come from the same Liberty file used for timing.
        run('cell-models', 'yosys', '-Q', '-T', '-p',
            f'read_liberty -ignore_miss_func {LIBERTY}; read_verilog final.v; hierarchy -check -top accumulator; '
            'proc; write_verilog -noattr gates.v')
        simulate('gates', out/'gates.v')
        run('power', 'openroad', '-no_init', '-exit', HERE/'power.tcl')
        run('images', 'openroad', '-gui', '-no_init', '-exit', HERE/'images.tcl')
        run('gds', 'klayout', '-zz', '-rd', f'out={out}', '-rm', HERE/'gds.py')
        deck = (LIB/'drc/FreePDK45.lydrc').read_text()
        if deck.count('\ndeep\n') != 1:
            raise SystemExit('Review the changed DRC deck')
        # Flat execution is quicker here. No rule is removed.
        (out/'flat.lydrc').write_text(deck.replace('\ndeep\n', '\n'))
        for name, gds in [('drc', 'accumulator.gds'), ('bad-drc', 'bad-drc.gds')]:
            run(name, 'klayout', '-zz', '-rd', f'in_gds={out/gds}', '-rd', f'report_file={out}/{name}.lyrdb',
                '-r', out/'flat.lydrc')
        (out/'reference.cdl').write_text((out/'final.cdl').read_text()+(LIB/'cdl/NangateOpenCellLibrary.cdl').read_text())
        lvs('lvs', out/'accumulator.gds')
        run('ports', 'klayout', '-zz', '-rd', f'out={out}', '-rm', HERE/'ports.py')
        lvs('bad-lvs', out/'bad-lvs.gds')
        result = gather(out)
        (out/'results.json').write_text(json.dumps(result, indent=2)+'\n')
        report['status'] = 'completed'
    except BaseException as error:
        report.update(status='failed', error=str(error))
        raise
    finally:
        report['artifacts'] = {p.name: sha(p) for p in sorted(out.iterdir()) if p.is_file() and p.name != 'report.json'}
        save()
    for name, passed in result['checks'].items():
        print('PASS' if passed else 'FAIL', name)
    if not all(result['checks'].values()):
        raise SystemExit('At least one check failed')


if __name__ == '__main__':
    main()
