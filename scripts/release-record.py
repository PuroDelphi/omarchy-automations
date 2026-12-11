#!/usr/bin/env python3
"""Record the checked GitHub build; the signed attestation authenticates it."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import zlib

import setup

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / 'dist/build-record.json'


def context():
    repository = os.environ['GITHUB_REPOSITORY']
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    if repository != setup.REPOSITORY or commit != os.environ['GITHUB_SHA']:
        raise ValueError('Build checkout does not match the GitHub source identity')
    if not re.fullmatch('[0-9a-f]{40}', commit):
        raise ValueError('Invalid source commit')
    if subprocess.check_output(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=ROOT):
        raise ValueError('Tracked build sources changed')
    ref = os.environ['GITHUB_REF']
    if ref.startswith('refs/tags/') and ref != 'refs/tags/' + setup.TAG:
        raise ValueError('Release tag does not match the checkout')
    archive = ROOT / 'dist' / setup.ARCHIVE
    subprocess.run([sys.executable, str(ROOT / 'scripts/sync-release-pin.py'), '--check'], check=True)
    return dict(schemaVersion=1, repository=repository, commit=commit, ref=ref,
                release_tag=setup.TAG,
                run_url=f"https://github.com/{repository}/actions/runs/{os.environ['GITHUB_RUN_ID']}/attempts/{os.environ['GITHUB_RUN_ATTEMPT']}",
                archive=dict(name=archive.name, sha256=hashlib.sha256(archive.read_bytes()).hexdigest()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    expected = context()
    if args.verify:
        record = json.loads(DESTINATION.read_text())
        if any(record.get(key) != value for key, value in expected.items()):
            raise ValueError('Build record does not match this run, commit, tag or package')
        print('Build record matches this GitHub run and the checkout-pinned package')
        return
    expected['build'] = dict(
        go_version=subprocess.check_output(['go', 'version'], text=True).strip(),
        go_environment=json.loads(subprocess.check_output(
            ['go', 'env', '-json', 'GOOS', 'GOARCH', 'GOAMD64', 'CGO_ENABLED', 'GOFLAGS', 'GOTOOLCHAIN'], text=True)),
        python_version=platform.python_version(), zlib_version=zlib.ZLIB_RUNTIME_VERSION,
        workflow_ref=os.environ['GITHUB_WORKFLOW_REF'])
    expected['binaries'] = {name: hashlib.sha256((ROOT / 'build' / name).read_bytes()).hexdigest()
                            for name in ('quatrrod', 'quatrroctl', 'quatrro-broker')}
    DESTINATION.write_text(json.dumps(expected, indent=2, sort_keys=True) + '\n')
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as summary:
        summary.write('### Checkout-pinned release build\n\n')
        summary.write(f"Commit: `{expected['commit']}`\n\nArchive SHA256: `{expected['archive']['sha256']}`\n\n")
        summary.write('The rebuilt archive matches the reviewed checkout pin.\n')


if __name__ == '__main__':
    main()
