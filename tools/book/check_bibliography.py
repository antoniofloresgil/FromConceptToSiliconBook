#!/usr/bin/env python3
"""Check references.bib against the book sources.

Every cited key must exist and every entry must be cited; two entries may not share an address; titles must be
protected with double braces, because the citation style otherwise prints "RISC-v"; and an entry without a year needs
an access date (`urldate`). With --online the addresses are also requested. Standard library only.
"""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
ENTRY = re.compile(r'^@(\w+)\{([^,\s]+),\n(.*?)^\}', re.S | re.M)
FIELD = re.compile(r'^  (\w+) = \{(.*)\},?$', re.M)
CITED = re.compile(r'(?<![\w.])@([A-Za-z][\w:-]*)')
CROSSREF = re.compile(r'(?:sec|fig|tbl|lst|eq|act)-')


def sources(root=ROOT):
    found = [p for folder in ('chapters', 'appendices', 'parts') for p in (root / folder).rglob('*.qmd')]
    return sorted(found + list(root.glob('*.qmd')))


def cited_keys(text):
    text = re.sub(r'^```.*?^```', '', text, flags=re.S | re.M)
    text = re.sub(r'`[^`\n]*`', '', text)
    return {k for k in CITED.findall(text) if not CROSSREF.match(k)}


def check(bib, cited):
    """List of problems of the bibliography text for the set of cited keys."""
    problems, entries, addresses = [], {}, defaultdict(list)
    if len(ENTRY.findall(bib)) != len(re.findall(r'^@', bib, re.M)):
        problems.append('an entry does not follow the file layout')
    for _, key, body in ENTRY.findall(bib):
        fields = dict(FIELD.findall(body))
        if key in entries:
            problems.append(f'{key}: defined twice')
        entries[key] = fields
        if not re.fullmatch(r'\{.*\}', fields.get('title', '')):
            problems.append(f'{key}: title is not protected with double braces')
        if 'year' not in fields and 'urldate' not in fields:
            problems.append(f'{key}: needs a year or an access date')
        if 'url' not in fields and 'doi' not in fields and 'isbn' not in fields:
            problems.append(f'{key}: needs a url, doi or isbn')
        if 'url' in fields:
            addresses[fields['url'].rstrip('/')].append(key)
    problems += [f'{", ".join(k)}: same address' for k in addresses.values() if len(k) > 1]
    problems += [f'{k}: never cited' for k in sorted(set(entries) - cited)]
    problems += [f'{k}: cited but not defined' for k in sorted(cited - set(entries))]
    return problems, entries


def fetch(item):
    key, url = item
    try:
        with urlopen(Request(url, headers={'User-Agent': 'Mozilla/5.0 (link check)'}), timeout=10) as reply:
            return key, url, reply.status
    except HTTPError as error:
        return key, url, error.code
    except OSError as error:
        return key, url, str(error)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--online', action='store_true', help='also request every address')
    args = parser.parse_args()
    cited = set().union(*(cited_keys(p.read_text(encoding='utf-8')) for p in sources()))
    problems, entries = check((ROOT / 'references.bib').read_text(encoding='utf-8'), cited)
    if args.online:
        items = [(k, f.get('url') or 'https://doi.org/' + f['doi']) for k, f in entries.items() if 'url' in f or 'doi' in f]
        with ThreadPoolExecutor(32) as pool:
            for key, url, status in pool.map(fetch, items):
                if status in (202, 401, 403, 429):  # publishers that refuse automated requests
                    print(f'REVIEW {key}: {status} {url}')
                elif status != 200:
                    problems.append(f'{key}: {status} {url}')
    for problem in problems:
        print('ERROR', problem)
    print(f'Bibliography: {len(entries)} entries, {len(problems)} problems')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
