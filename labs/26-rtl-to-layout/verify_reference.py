#!/usr/bin/env python3
"""Recompute the published results from the saved reports. Runs no EDA tool."""
import json
from run import HERE, RECIPES, ROOT, gather, sha

REF = HERE/'reference'


def require(condition, message):
    if not condition:
        raise SystemExit('FAIL '+message)


report = json.loads((REF/'report.json').read_text())
require(report['status'] == 'completed', 'the reference run did not complete')
require(report['recipes'] == {p.relative_to(ROOT).as_posix(): sha(p) for p in RECIPES},
        'a source file changed after the reference run; run the flow again')
for path in REF.iterdir():
    if path.name not in ['report.json', 'periods.json']:
        require(sha(path) == report['artifacts'].get(path.name), f'{path.name} is not the file the run produced')
results = gather(REF)
require(results == json.loads((REF/'results.json').read_text()), 'results.json disagrees with the reports')
require(all(results['checks'].values()), 'the reference run has a failed check')
rows = json.loads((REF/'periods.json').read_text())
require([r['period_ns'] for r in rows] == sorted({r['period_ns'] for r in rows}, reverse=True), 'repeated or unordered periods')
own = [r for r in rows if r['period_ns'] == report['period_ns']]
require(len(own) == 1 and own[0]['results'] == results and own[0]['report_sha256'] == sha(REF/'report.json'),
        'the period table does not contain the reference run')
for row in rows:
    final = row['results']['stages']['final']
    require(row['results']['checks']['setup met'] == (final['setup_ns'] >= 0)
            and row['results']['checks']['hold met'] == (final['hold_ns'] >= 0), 'a timing verdict disagrees with its slack')
print(f'PASS {len(results["checks"])} checks recomputed from saved reports; {len(rows)} clock periods; no tool was run')
