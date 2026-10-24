#!/usr/bin/env python3
"""Build and verify a self-contained Zenodo archive from prepared data shards."""
import csv
import hashlib
import json
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def main():
    dest = ROOT / 'dist/zenodo'
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / 'RFT-FaultBench-full.tar.gz'
    expected = {r['path']: r['sha256'] for r in csv.DictReader((ROOT / 'metadata/files.csv').open())}
    payload_paths = set(expected)
    companions = []
    for name in ['README.md', 'LICENSE', 'NOTICE.md', 'CHANGELOG.md', 'DIRECTORY.txt', 'RUN_DIRECTORY.txt', '.gitignore', '.gitattributes']:
        companions.append(ROOT / name)
    for folder in ['metadata', 'examples', 'scripts', 'docs', 'zenodo']:
        companions.extend(p for p in (ROOT / folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p != ROOT / 'metadata/downloads.json')
    with tarfile.open(target.with_suffix('.tmp'), 'w:gz', compresslevel=6) as out:
        for source in sorted((ROOT / 'dist').glob('rft-faultbench-*.tar.gz')):
            with tarfile.open(source, 'r|gz') as archive:
                for member in archive:
                    assert member.isfile() and member.name in payload_paths
                    stream = archive.extractfile(member)
                    member.name = 'RFT-FaultBench/' + member.name
                    member.pax_headers = {k: v for k, v in member.pax_headers.items() if k not in ('path', 'linkpath')}
                    with stream:
                        out.addfile(member, stream)
            print('Included ' + source.name, flush=True)
        for p in sorted(companions):
            name = p.relative_to(ROOT).as_posix()
            expected[name] = digest(p)
            info = out.gettarinfo(str(p), arcname='RFT-FaultBench/' + name)
            info.uid = info.gid = 0
            info.uname = info.gname = ''
            info.mode = 0o644
            with p.open('rb') as f:
                out.addfile(info, f)
    target.with_suffix('.tmp').replace(target)
    seen = set()
    with tarfile.open(target, 'r|gz') as archive:
        for member in archive:
            p = Path(member.name)
            assert member.isfile() and not p.is_absolute() and '..' not in p.parts
            name = p.relative_to('RFT-FaultBench').as_posix()
            assert name in expected and name not in seen
            h = hashlib.sha256()
            with archive.extractfile(member) as f:
                for b in iter(lambda: f.read(1024 * 1024), b''):
                    h.update(b)
            assert h.hexdigest() == expected[name], name
            seen.add(name)
    assert seen == expected.keys()
    asset = dict(file=target.name, bytes=target.stat().st_size, sha256=digest(target), files=len(seen), runs=2630)
    version = json.loads((ROOT / 'zenodo/version.json').read_text())
    record_url = 'https://zenodo.org/records/' + str(version['record_id'])
    asset['url'] = record_url + '/files/' + target.name + '?download=1'
    manifest = dict(host='Zenodo', previous_record='https://zenodo.org/records/20044882', concept_doi=version['concept_doi'], version=version['version'], doi=version['doi'], record_url=record_url, published=False, extract_at='parent of desired RFT-FaultBench directory', assets=[asset])
    text = json.dumps(manifest, indent=2) + '\n'
    (ROOT / 'metadata/downloads.json').write_text(text)
    (dest / 'downloads.json').write_text(text)
    (dest / 'SHA256SUMS').write_text(asset['sha256'] + '  ' + asset['file'] + '\n')
    print(json.dumps(dict(valid=True, **asset)), flush=True)


if __name__ == '__main__':
    main()
