#!/usr/bin/env python3
"""Keep the reports of a completed run, plus a table of other clock periods."""
import argparse
import json
from pathlib import Path
import shutil
from run import HERE, RECIPES, ROOT, gather, sha

KEEP = {'.txt', '.rpt', '.json', '.lyrdb', '.csv', '.v', '.sdc', '.png'}


def completed(folder):
    report = json.loads((folder/'report.json').read_text())
    if report['status'] != 'completed':
        raise SystemExit(f'{folder} did not complete')
    if report['recipes'] != {p.relative_to(ROOT).as_posix(): sha(p) for p in RECIPES}:
        raise SystemExit(f'{folder} was made with other source files')
    for name, digest in report['artifacts'].items():
        if sha(folder/name) != digest:
            raise SystemExit(f'{folder/name} changed after the run')
    if gather(folder) != json.loads((folder/'results.json').read_text()):
        raise SystemExit(f'{folder}/results.json disagrees with its reports')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    parser.add_argument('--periods', type=Path, nargs='*', default=[], help='runs that differ only in --period')
    parser.add_argument('--reference-dir', type=Path, default=HERE/'reference')
    args = parser.parse_args()
    target = args.reference_dir.resolve()
    if target.exists():
        raise SystemExit(f'{target} already exists')
    main_report = completed(args.run)
    rows = []
    for folder in [args.run, *args.periods]:
        report = completed(folder)
        if any(report[k] != main_report[k] for k in ['image', 'technology', 'tools']):
            raise SystemExit(f'{folder} used other tools or technology')
        results = json.loads((folder/'results.json').read_text())
        rows.append({'period_ns': report['period_ns'], 'report_sha256': sha(folder/'report.json'), 'results': results})
    target.mkdir(parents=True)
    for path in sorted(args.run.iterdir()):
        if path.is_file() and path.suffix in KEEP and path.name != 'layout.png':
            shutil.copyfile(path, target/path.name)
    rows.sort(key=lambda row: -row['period_ns'])
    (target/'periods.json').write_text(json.dumps(rows, indent=1)+'\n')
    print('Collected', len(rows), 'runs in', target)


if __name__ == '__main__':
    main()
