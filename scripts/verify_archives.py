#!/usr/bin/env python3
"""Verify prepared archives against per-file hashes without extracting them."""
import argparse
import csv
import hashlib
import json
import tarfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def verify(root, workers=4):
    expected = {r['path']: r for r in csv.DictReader((root / 'metadata/files.csv').open())}
    assets = json.loads((root / 'dist/downloads.json').read_text())['assets']
    def one(asset):
        path = root / 'dist' / asset['file']
        assert path.stat().st_size == asset['bytes']
        h = hashlib.sha256()
        with path.open('rb') as f:
            for block in iter(lambda: f.read(1024 * 1024), b''):
                h.update(block)
        assert h.hexdigest() == asset['sha256']
        seen = set()
        with tarfile.open(path, 'r|gz') as archive:
            for member in archive:
                p = Path(member.name)
                assert member.isfile() and not p.is_absolute() and '..' not in p.parts
                assert member.name in expected and member.name not in seen
                row = expected[member.name]
                assert member.size == int(row['bytes'])
                h = hashlib.sha256()
                stream = archive.extractfile(member)
                assert stream is not None
                with stream:
                    for block in iter(lambda: stream.read(1024 * 1024), b''):
                        h.update(block)
                assert h.hexdigest() == row['sha256'], member.name
                seen.add(member.name)
        assert len(seen) == asset['files']
        print(f"verified {asset['file']}: {len(seen)} members", flush=True)
        return seen
    all_seen = set()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for seen in pool.map(one, assets):
            assert all_seen.isdisjoint(seen)
            all_seen.update(seen)
    assert all_seen == expected.keys()
    return dict(valid=True, archives=len(assets), files=len(all_seen), bytes=sum(a['bytes'] for a in assets), checks='Archive SHA256, exact membership, sizes, every payload SHA256, no links or unsafe paths')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT)
    p.add_argument('--workers', type=int, default=4)
    a = p.parse_args()
    print(json.dumps(verify(a.root, a.workers), indent=2))
