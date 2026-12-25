#!/usr/bin/env python3
"""Recompute the published LibreLane results from the saved reports. Runs no EDA tool."""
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
saved = {p.relative_to(REF).as_posix(): sha(p) for p in REF.rglob('*') if p.is_file()}
for name in ['report.json', 'results.json']:
    saved.pop(name)
require(saved and all(report['artifacts'].get(n) == digest for n, digest in saved.items()), 'a saved report is not the one the run produced')
results = gather(REF)
require(results == json.loads((REF/'results.json').read_text()), 'results.json disagrees with the reports')
require(all(results['checks'].values()), 'the reference run has a failed check')
print(f'PASS {len(results["checks"])} checks recomputed from the saved reports of {len(results["cases"])} LibreLane runs; no tool was run')
