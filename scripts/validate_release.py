#!/usr/bin/env python3
"""Validate membership, counts, seed splits, support draws and payload integrity."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def validate(root, full=False, metadata_only=False, workers=8):
    root = Path(root)
    rows = json.loads((root / 'metadata/registry.json').read_text())
    lookup = {r['run_id']: r for r in rows}
    assert len(rows) == len(lookup) == 2630
    assert [r['row_index'] for r in rows] == list(range(2630))
    assert len({r['release_path'] for r in rows}) == 2630
    actual = dict(runs=len(rows), normal=sum(r['label'] == 0 for r in rows), injected=sum(r['label'] == 1 for r in rows), train_steps=sum(r['actual_steps'] for r in rows), trajectories=sum(r['trajectories'] for r in rows), compound=sum(r['label'] == 1 and not r['single_fault'] for r in rows))
    assert actual == dict(runs=2630, normal=339, injected=2291, train_steps=72100, trajectories=2617600, compound=55)
    assert actual == json.loads((root / 'metadata/statistics.json').read_text())['totals']
    assert Counter(r['framework'] for r in rows) == Counter(openrlhf=979, agentevolver=752, trl=899)
    folds = {}
    test_ids = []
    for f in range(5):
        sp = json.loads((root / f'metadata/splits/fold{f}.json').read_text())
        folds[f] = sp
        for name in ['train', 'calibration', 'validation', 'validation_failures', 'test', 'unused']:
            assert len(sp[name]) == len(set(sp[name]))
            assert set(sp[name]) <= lookup.keys()
        seedsets = {name: {lookup[i]['group'] for i in sp[name]} for name in ['train', 'calibration', 'test', 'validation']}
        assert seedsets['train'].isdisjoint(seedsets['test'])
        assert seedsets['train'].isdisjoint(seedsets['calibration'])
        assert seedsets['test'].isdisjoint(seedsets['calibration'])
        assert seedsets['validation'] <= seedsets['calibration']
        assert set(sp['validation']) == set(sp['calibration']) | set(sp['validation_failures'])
        assert all(lookup[i]['label'] == 0 for i in sp['calibration'])
        assert all(lookup[i]['label'] == 1 for i in sp['validation_failures'])
        assert all(lookup[i]['fold'] == f for i in sp['test'])
        used = set(sp['train']) | set(sp['validation']) | set(sp['test'])
        assert used.isdisjoint(sp['unused']) and used | set(sp['unused']) == lookup.keys()
        test_ids.extend(sp['test'])
    assert len(test_ids) == 2630 and set(test_ids) == lookup.keys()
    draws = json.loads((root / 'metadata/splits/one_shot_support.json').read_text())
    assert len(draws) == 25 and len({(d['repeat'], d['fold']) for d in draws}) == 25
    for d in draws:
        rr = [lookup[i] for i in d['run_ids']]
        assert len(rr) == len(set(d['run_ids'])) == 39
        assert set(d['run_ids']) <= set(folds[d['fold']]['train'])
        normal = Counter((r['framework'], r['task_name']) for r in rr if r['label'] == 0)
        fault = Counter((r['framework'], r['diagnosis_label']) for r in rr if r['single_fault'])
        assert len(normal) == 15 and set(normal.values()) == {1}
        assert len(fault) == 24 and set(fault.values()) == {1}
    exclusions = list(csv.DictReader((root / 'metadata/audit/evaluation_exclusions.csv').open()))
    assert len(exclusions) == 522 and set(r['run_id'] for r in exclusions).isdisjoint(lookup)
    files = list(csv.DictReader((root / 'metadata/files.csv').open()))
    assert len({f['path'] for f in files}) == len(files)
    totals = Counter()
    per_run = Counter()
    for f in files:
        path = Path(f['path'])
        assert not path.is_absolute() and '..' not in path.parts
        assert f['run_id'] in lookup
        assert path.is_relative_to(lookup[f['run_id']]['release_path'])
        totals[f['role']] += int(f['records'])
        per_run[f['run_id'], f['role']] += int(f['records'])
    assert totals['train_steps'] == 72100 and totals['trajectories'] == 2617600
    for r in rows:
        assert per_run[r['run_id'], 'train_steps'] == r['actual_steps']
        assert per_run[r['run_id'], 'trajectories'] == r['trajectories']
        assert ('/normal/' in r['release_path']) == (r['label'] == 0)
        if not metadata_only:
            assert json.loads((root / r['source_metadata']).read_text()) == r
    if not metadata_only:
        def check(f):
            p = root / f['path']
            assert not p.is_symlink() and p.stat().st_size == int(f['bytes']), f['path']
            if full:
                h = hashlib.sha256()
                with p.open('rb') as stream:
                    for block in iter(lambda: stream.read(1024 * 1024), b''):
                        h.update(block)
                assert h.hexdigest() == f['sha256'], f['path']
            return True
        with ThreadPoolExecutor(max_workers=workers) as pool:
            assert all(pool.map(check, files))
    return dict(valid=True, counts=actual, files=len(files), folds=5, support_draws=25, mode='metadata_only' if metadata_only else ('full_sha256' if full else 'file_sizes'), scope='Data integrity and protocol reconciliation; not a scientific certification.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT)
    group = p.add_mutually_exclusive_group()
    group.add_argument('--full', action='store_true')
    group.add_argument('--metadata-only', action='store_true')
    p.add_argument('--workers', type=int, default=8)
    args = p.parse_args()
    print(json.dumps(validate(args.root, args.full, args.metadata_only, args.workers), indent=2))
