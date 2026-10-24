#!/usr/bin/env python3
"""Standard-library streaming loader. Canonical labels live in metadata/registry.json."""
import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_registry(root=ROOT):
    return json.loads((Path(root) / 'metadata/registry.json').read_text())


def jsonl(path):
    with Path(path).open(encoding='utf-8') as stream:
        for line in stream:
            if line.strip():
                yield json.loads(line)


def iter_steps(run, root=ROOT):
    """Native records: OpenRLHF has global_step; AgentEvolver/TRL use step."""
    yield from jsonl(Path(root) / run['metric_path'])


def iter_trajectories(run, root=ROOT):
    """Training trajectories only; excludes validation/probe and alternate views."""
    for name in run['trajectory_files']:
        yield from jsonl(Path(root) / name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--framework', choices=['openrlhf', 'agentevolver', 'trl'])
    parser.add_argument('--task')
    parser.add_argument('--run-id')
    parser.add_argument('--limit', type=int, default=1)
    args = parser.parse_args()
    selected = [r for r in load_registry(args.root) if
                (not args.framework or r['framework'] == args.framework) and
                (not args.task or r['task_name'] == args.task) and
                (not args.run_id or r['run_id'] == args.run_id)]
    if not selected:
        parser.error('No matching run')
    for run in selected[:args.limit]:
        print(json.dumps({k: run[k] for k in ['run_id', 'framework', 'task_name', 'condition', 'diagnosis_label', 'actual_steps', 'trajectories']}))
        if not (args.root / run['metric_path']).is_file():
            parser.error('Telemetry not installed. Extract the data archives first; see docs/DOWNLOAD.md.')
        print('step_fields:', sorted(next(iter_steps(run, args.root))))
        print('trajectory_fields:', sorted(next(iter_trajectories(run, args.root))))


if __name__ == '__main__':
    main()
