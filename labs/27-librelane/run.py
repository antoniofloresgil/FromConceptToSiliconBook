#!/usr/bin/env python3
"""The 28-line accumulator through LibreLane Classic, four times. Run in the LibreLane image."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DESIGN = ROOT/'labs/07-implementation'
INPUTS = [DESIGN/n for n in ['rtl/accumulator.sv', 'config.yaml', 'pin_order.cfg']]
OVERLAYS = [HERE/n for n in ['strict.yaml', 'fanout.yaml', 'clock-8ns.yaml']]
RECIPES = [*INPUTS, *OVERLAYS, HERE/'run.py']
PDK = '8afc8346a57fe1ab7934ba5a6056ea8b43078e71'
# Case, files added to config.yaml, and the exit code that the book reports.
CASES = {'baseline': ([], 0), 'strict': (['strict.yaml'], 2),
         'repaired': (['strict.yaml', 'fanout.yaml'], 0), 'faster': (['clock-8ns.yaml'], 0)}
SLOW = 'max_ss_100C_1v60'
KEEP = {'final/metrics.json': 'metrics.json', 'resolved.json': 'resolved.json', 'warning.log': 'warnings.txt',
        '*-openroad-stapostpnr/summary.rpt': 'timing-summary.rpt',
        f'*-openroad-stapostpnr/{SLOW}/checks.rpt': 'slow-corner-checks.rpt',
        f'*-openroad-stapostpnr/{SLOW}/max.rpt': 'slow-corner-setup.rpt',
        '*-misc-reportmanufacturability/*.rpt': 'manufacturability.rpt'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def gather(out):
    """Every number quoted in the book, read back from the reports of each case."""
    report = json.loads((out/'report.json').read_text())
    result = {'cases': {}}
    for name in CASES:
        folder = out/name
        m = json.loads((folder/'metrics.json').read_text())
        corner = 'timing__setup__ws__corner:nom_tt_025C_1v80'
        result['cases'][name] = {
            'exit_code': report['cases'][name]['exit_code'],
            'cells': m['design__instance__count__stdcell'], 'cell_area_um2': round(m['design__instance__area__stdcell'], 1),
            'core_area_um2': round(m['design__core__area'], 1), 'hold_buffers': m['design__instance__count__hold_buffer'],
            'setup_typical_ns': round(m[corner], 3), 'setup_worst_ns': round(m['timing__setup__ws'], 3),
            'hold_worst_ns': round(m['timing__hold__ws'], 3),
            'slow_edges': m['design__max_slew_violation__count'], 'overloads': m['design__max_cap_violation__count'],
            'wire_um': m['route__wirelength'], 'power_uw': round(m['power__total']*1e6, 1),
            'drc': [m['route__drc_errors'], m['magic__drc_error__count'], m['klayout__drc_error__count']],
            'lvs_errors': m['design__lvs_error__count'], 'layout_differences': m['design__xor_difference__count'],
            'antenna': m['antenna__violating__nets']}
    proof = {n: list(map(int, re.search(r'(\d+) are proven and (\d+) are unproven', (out/f'{n}.txt').read_text()).groups()))
             for n in ['equivalence', 'altered-equivalence']}
    result['equivalence_proven_unproven'] = proof
    c = result['cases']
    result['checks'] = {
        'every case ends with the reported exit code': all(c[n]['exit_code'] == code for n, (_, code) in CASES.items()),
        'baseline exits with 0 and still has slow edges': c['baseline']['exit_code'] == 0 and c['baseline']['slow_edges'] > 0,
        'strict finds the same layout and rejects it': {k: v for k, v in c['strict'].items() if k != 'exit_code'}
                                                        == {k: v for k, v in c['baseline'].items() if k != 'exit_code'},
        'faster exits with 0 and misses setup': c['faster']['exit_code'] == 0 and c['faster']['setup_worst_ns'] < 0,
        'repaired meets timing and electrical limits': min(c['repaired']['setup_worst_ns'], c['repaired']['hold_worst_ns']) >= 0
                                                       and c['repaired']['slow_edges'] == c['repaired']['overloads'] == 0,
        'geometry and connections clean in every case': all(not any(x['drc']) and not x['lvs_errors'] and not x['antenna']
                                                             and not x['layout_differences'] for x in c.values()),
        'repaired gates equivalent to the RTL': proof['equivalence'] == [18, 0],
        'altered gates rejected': proof['altered-equivalence'][1] > 0}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', default='labs/build/librelane')
    parser.add_argument('--threads', type=int, default=4, help='threads for each of the four runs')
    args = parser.parse_args()
    out = (ROOT/args.output_dir).resolve()
    if not out.is_relative_to(ROOT/'labs/build') or out.exists():
        raise SystemExit('Choose a new directory inside labs/build')
    design = out/'design'
    for source in INPUTS:
        target = design/source.relative_to(DESIGN)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    for source in OVERLAYS:
        shutil.copyfile(source, design/source.name)
    report = {'status': 'running', 'image': os.environ.get('LAB_IMAGE', 'unrecorded'), 'pdk': {'sky130': PDK}, 'tools': {},
              'recipes': {p.relative_to(ROOT).as_posix(): sha(p) for p in RECIPES}, 'cases': {}}
    def flow(name):
        extra, expected = CASES[name]
        argv = ['librelane', '--log-level', 'WARNING', '--hide-progress-bar', '-j', str(args.threads), '--run-tag', name, 'config.yaml', *extra]
        folder, run = out/name, design/'runs'/name
        folder.mkdir()
        started = time.monotonic()
        with (folder/'console.txt').open('w') as log:
            code = subprocess.run(argv, cwd=design, stdout=log, stderr=subprocess.STDOUT, timeout=600).returncode
        seconds = round(time.monotonic()-started, 1)
        for pattern, target in KEEP.items():
            found = list(run.glob(pattern))
            if len(found) != 1:
                raise SystemExit(f'{name}: expected one {pattern}, found {len(found)}')
            shutil.copyfile(found[0], folder/target)
        lines = (folder/'warnings.txt').read_text().splitlines()
        (folder/'warnings.txt').write_text('\n'.join(dict.fromkeys(lines))+'\n')
        print(f'{seconds:6.1f} s  {name}: exit code {code}', flush=True)
        return name, {'argv': argv, 'exit_code': code, 'expected': expected, 'seconds': seconds,
                      'steps': len([p for p in run.iterdir() if re.match(r'\d+-', p.name)]),
                      'gds_sha256': sha(run/'final/gds/accumulator.gds')}

    def prove(name, netlist, expected):
        library = Path(os.environ['PDK_ROOT'])/f'ciel/sky130/versions/{PDK}/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib'
        side = ('hierarchy -check -top accumulator; flatten; proc; opt; select -set inner w:* x:* %d; '
                'rename -hide @inner; select -clear; rename accumulator {0}; design -stash {0}; ')
        script = (f'read_verilog -sv {INPUTS[0]}; '+side.format('gold')+f'read_liberty -ignore_miss_func {library}; read_verilog {netlist}; '
                  # Tap and fill cells carry no logic and have no logic model.
                  'delete t:sky130_fd_sc_hd__tapvpwrvgnd_* t:sky130_fd_sc_hd__fill_*; '
                  + side.format('gate')+'design -copy-from gold -as gold gold; design -copy-from gate -as gate gate; '
                  'equiv_make gold gate equiv; hierarchy -top equiv; equiv_simple; equiv_induct -seq 5; equiv_status -assert')
        with (out/f'{name}.txt').open('w') as log:
            code = subprocess.run(['yosys', '-Q', '-T', '-p', script], stdout=log, stderr=subprocess.STDOUT, timeout=120).returncode
        if code != expected:
            raise SystemExit(f'{name}: exit code {code}; read {out/(name+".txt")}')

    try:
        for tool, argv in {'librelane': ['librelane', '--version'], 'openroad': ['openroad', '-version'], 'yosys': ['yosys', '-V'],
                           'klayout': ['klayout', '-v'], 'magic': ['magic', '--version'], 'verilator': ['verilator', '--version']}.items():
            report['tools'][tool] = subprocess.run(argv, capture_output=True, text=True, check=True).stdout.splitlines()[0].strip()
        with ThreadPoolExecutor(len(CASES)) as pool:
            report['cases'] = dict(pool.map(flow, CASES))
        gates = (design/'runs/repaired/final/nl/accumulator.nl.v').read_text()
        (out/'final.v').write_text(gates)
        # Control: one NAND becomes a NOR. The proof must now fail.
        altered, changed = re.subn(r'sky130_fd_sc_hd__nand2_(\d)', r'sky130_fd_sc_hd__nor2_\1', gates, count=1)
        if changed != 1:
            raise SystemExit('No gate to alter; choose another cell for the control')
        (out/'altered.v').write_text(altered)
        prove('equivalence', out/'final.v', 0)
        prove('altered-equivalence', out/'altered.v', 1)
        shutil.copyfile(next((design/'runs/repaired').glob('*-klayout-render/accumulator.png')), out/'layout.png')
        report['status'] = 'completed'
    except BaseException as error:
        report.update(status='failed', error=str(error))
        raise
    finally:
        report['artifacts'] = {p.relative_to(out).as_posix(): sha(p) for p in sorted(out.rglob('*'))
                               if p.is_file() and design not in p.parents and p.name not in ['report.json', 'results.json']}
        (out/'report.json').write_text(json.dumps(report, indent=2)+'\n')
    result = gather(out)
    (out/'results.json').write_text(json.dumps(result, indent=2)+'\n')
    for name, passed in result['checks'].items():
        print('PASS' if passed else 'FAIL', name)
    if not all(result['checks'].values()):
        raise SystemExit('At least one check failed')


if __name__ == '__main__':
    main()
