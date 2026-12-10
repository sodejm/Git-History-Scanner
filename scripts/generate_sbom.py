#!/usr/bin/env python3
"""Generate a reviewed source and declared runtime dependency inventory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BOM = ROOT / 'sbom.cdx.json'
SOURCE = 'gitHistoryScanner.py'
# Review imports, runtime requirements, and inventory when changing this value.
REVIEWED_SOURCE_SHA256 = '0b0963e75f45cc4dbc99f2ae5656814f8a4a70f1ca59c5ec11a1a0908617bc4d'
REVIEWED_README_SHA256 = 'd3b0609423e25777939786bbaf8368191f877bea675bbd5292b33b1696cd49df'
ALLOWED = {'LICENSE', SOURCE, 'sbom.cdx.json', 'scripts/generate_sbom.py', '.github/workflows/sbom.yml'}


def generate():
    tracked = subprocess.check_output(['git', 'ls-files', '--stage', '-z'], cwd=ROOT)
    for record in tracked.split(b'\0'):
        if not record:
            continue
        metadata, path = record.split(b'\t', 1)
        mode, _, stage = metadata.split()
        name = os.fsdecode(path)
        if mode != b'100644' or stage != b'0' or not (name.endswith('.md') or name in ALLOWED):
            raise ValueError(f'Unreviewed tracked file: {name!r}; update inventory and its scope.')
    digest = hashlib.sha256((ROOT / SOURCE).read_bytes()).hexdigest()
    if digest != REVIEWED_SOURCE_SHA256:
        raise ValueError('Source changed: review its imports and runtime requirements, then update the inventory generator and reviewed hash.')
    if hashlib.sha256((ROOT / 'README.md').read_bytes()).hexdigest() != REVIEWED_README_SHA256:
        raise ValueError('README changed: review its runtime requirements and update the reviewed hash.')
    root = 'repository:sodejm/Git-History-Scanner'
    source = 'file:gitHistoryScanner.py'
    gitpython = 'pkg:pypi/gitpython@2.1.1'
    prettytable = 'pkg:pypi/prettytable'
    python = 'runtime:python-3'
    bom = {
        '$schema': 'https://cyclonedx.org/schema/bom-1.6.schema.json',
        'bomFormat': 'CycloneDX', 'specVersion': '1.6', 'version': 1,
        'metadata': {'component': {'type': 'application', 'bom-ref': root,
            'name': 'Git-History-Scanner', 'externalReferences': [{'type': 'vcs', 'url': 'https://github.com/sodejm/Git-History-Scanner'}]}},
        'components': [
            {'type': 'file', 'bom-ref': source, 'name': SOURCE, 'hashes': [{'alg': 'SHA-256', 'content': digest}]},
            {'type': 'library', 'bom-ref': gitpython, 'name': 'GitPython', 'version': '2.1.1', 'purl': gitpython,
             'description': 'Version documented in README; no resolved lockfile or transitive inventory.'},
            {'type': 'library', 'bom-ref': prettytable, 'name': 'prettytable', 'purl': prettytable,
             'description': 'Directly imported dependency; version is not pinned.'},
            {'type': 'framework', 'bom-ref': python, 'name': 'Python', 'version': '3',
             'description': 'External runtime documented in README; version and distribution are not pinned.'},
        ],
        'dependencies': [{'ref': root, 'dependsOn': [source, gitpython, prettytable, python]}, {'ref': source, 'dependsOn': [gitpython, prettytable, python]}, {'ref': gitpython}, {'ref': prettytable}, {'ref': python}],
    }
    return (json.dumps(bom, indent=2) + '\n').encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    try:
        expected = generate()
        if args.check:
            if not BOM.is_file() or BOM.read_bytes() != expected:
                raise ValueError('SBOM missing or stale; regenerate it after reviewing dependencies.')
        else:
            BOM.write_bytes(expected)
    except (OSError, subprocess.CalledProcessError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1
    print('SBOM current' if args.check else 'SBOM generated')
    return 0


if __name__ == '__main__':
    sys.exit(main())
