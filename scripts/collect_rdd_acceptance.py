#!/usr/bin/env python3
# Run me when: collecting pinned LOS acceptance-reference evidence offline.
"""Run pinned acceptance tests and print a reviewable JSON receipt.

The default runs each catalog test file independently. --project-collection
collects the whole project, then runs only matching catalog marker/path pairs.

Set RDD_LOS_REPO to a clean Foundation-pinned checkout and RDD_LOS_PYTHON to
its locked interpreter. Run from the Compliance root, redirecting stdout to a
separate temporary receipt for review before replacing any checked artifact.
"""
import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-collection", action="store_true", help="collect the whole project, then select exact catalog markers and paths")
    args = parser.parse_args()
    los = Path(os.environ['RDD_LOS_REPO']).resolve()
    python = os.environ['RDD_LOS_PYTHON']
    lock = json.loads((ROOT / 'suite.lock.json').read_text())
    manifest = json.loads((ROOT / 'suite_data/manifest.json').read_text())
    pin = manifest['core']['native_pins']['los']
    head = subprocess.check_output(['git', '-C', str(los), 'rev-parse', 'HEAD'], text=True).strip()
    dirty = subprocess.check_output(['git', '-C', str(los), 'status', '--porcelain', '--untracked-files=all'], text=True)
    if head != pin or dirty:
        raise ValueError('LOS checkout is not clean at Foundation pin')
    catalog = json.loads((ROOT / 'suite_data/catalog/mapping.json').read_text())['rows']
    rows = [r for r in catalog if r['repository'] == 'los' and r['kind'] == 'acceptance_test']
    paths = sorted({p for row in rows for p in row['test_paths']})
    with tempfile.TemporaryDirectory(prefix='rdd-acceptance-') as temp:
        def run(item):
            index, path = item
            output = Path(temp) / f'{index}.json'
            env = {k: v for k, v in os.environ.items() if not k.startswith(
                ('RUN_LIVE_', 'ANTHROPIC_', 'OPENAI_', 'LANGCHAIN_', 'LANGSMITH_'))}
            env.update(PYTHONPATH=os.pathsep.join((str(ROOT), str(los / 'src'))), RDD_ACCEPTANCE_OUT=str(output))
            try:
                process = subprocess.run([python, '-m', 'pytest', '-q', '-p',
                    'scripts.rdd_acceptance_pytest_plugin', path], cwd=los, env=env,
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=90)
                result = json.loads(output.read_text()) if output.exists() else {'items': []}
                result.update(path=path, process_status=process.returncode)
            except subprocess.TimeoutExpired:
                result = {'path': path, 'process_status': 'timeout', 'items': []}
            return result
        if args.project_collection:
            output = Path(temp) / 'project.json'
            selection = Path(temp) / 'selection.json'
            selection.write_text(json.dumps({row['id']: row['test_paths'] for row in rows}))
            env = {k: v for k, v in os.environ.items() if not k.startswith(
                ('RUN_LIVE_', 'ANTHROPIC_', 'OPENAI_', 'LANGCHAIN_', 'LANGSMITH_'))}
            env.update(PYTHONPATH=os.pathsep.join((str(ROOT), str(los / 'src'))),
                       RDD_ACCEPTANCE_OUT=str(output), RDD_ACCEPTANCE_SELECTION=str(selection))
            try:
                process = subprocess.run([python, '-m', 'pytest', '-q', '-p',
                    'scripts.rdd_acceptance_pytest_plugin'], cwd=los, env=env,
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
                result = json.loads(output.read_text()) if output.exists() else {'items': []}
                items = result['items']
                files = [{'path': path, 'process_status': process.returncode,
                          'items': [item for item in items if item['nodeid'].split('::', 1)[0] == path]}
                         for path in paths]
            except subprocess.TimeoutExpired:
                files = [{'path': path, 'process_status': 'timeout', 'items': []} for path in paths]
        else:
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                files = list(pool.map(run, enumerate(paths)))
    by_path = {f['path']: f for f in files}
    records = []
    for row in rows:
        executions = [i for p in row['test_paths'] for i in by_path[p]['items'] if row['id'] in i['markers']]
        if (executions and all(by_path[p]['process_status'] == 0 for p in row['test_paths'])
                and all(i['outcomes'] == {'setup': 'passed', 'call': 'passed', 'teardown': 'passed'} for i in executions)):
            records.append({'id': row['id'], 'test_paths': row['test_paths'], 'executions': executions})
    basis = ('Clean Foundation-pinned LOS checkout; normal whole-project pytest collection, then exact catalog marker and path selection. File and marked-test outcomes retained; failed or missing tests remain held.' if args.project_collection else 'Isolated clean Foundation-pinned LOS checkout; each catalog test file executed independently with pytest, synthetic data and live provider flags removed. File outcomes and marked test outcomes are retained. Failed or missing tests remain held.')
    result = {'bundle_id': lock['bundle_id'], 'los_revision': pin,
              'basis': basis,
              'files': files, 'records': records}
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (KeyError, OSError, ValueError, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
