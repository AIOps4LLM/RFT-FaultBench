#!/usr/bin/env python3
"""Create checksummed payload archives by framework/task; no network operations."""
import argparse
import csv
import hashlib
import json
import tarfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def package(root, workers=4):
    rows = json.loads((root / 'metadata/registry.json').read_text())
    by_id = {r['run_id']: r for r in rows}
    groups = defaultdict(list)
    for f in csv.DictReader((root / 'metadata/files.csv').open()):
        r = by_id[f['run_id']]
        groups[r['framework'], r['task_name']].append(f)
    dist = root / 'dist'
    dist.mkdir(exist_ok=True)
    def one(item):
        (fw, task), files = item
        name = f'rft-faultbench-{fw}-{task}.tar.gz'
        target = dist / name
        temporary = target.with_suffix('.tmp')
        with tarfile.open(temporary, 'w:gz', compresslevel=6) as archive:
            for f in sorted(files, key=lambda x: x['path']):
                p = root / f['path']
                info = archive.gettarinfo(str(p), arcname=f['path'])
                assert info.isfile() and not p.is_symlink()
                info.uid = info.gid = 0
                info.uname = info.gname = ''
                info.mode = 0o644
                with p.open('rb') as stream:
                    archive.addfile(info, stream)
        temporary.replace(target)
        h = hashlib.sha256()
        with target.open('rb') as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b''):
                h.update(block)
        result = dict(file=name, framework=fw, task=task, bytes=target.stat().st_size, sha256=h.hexdigest(), files=len(files), runs=len({f['run_id'] for f in files}))
        print(json.dumps(result), flush=True)
        return result
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(one, sorted(groups.items())))
    text = json.dumps(dict(format='tar.gz', extract_at='repository root', published=False, assets=results), indent=2) + '\n'
    (root / 'metadata/downloads.json').write_text(text)
    (dist / 'downloads.json').write_text(text)
    (dist / 'SHA256SUMS').write_text(''.join(f"{r['sha256']}  {r['file']}\n" for r in results))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT)
    p.add_argument('--workers', type=int, default=4)
    a = p.parse_args()
    package(a.root, a.workers)
