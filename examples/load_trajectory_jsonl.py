"""Example: stream trajectories without reading supplementary/probe records."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from load_dataset import load_registry, iter_trajectories

run = next(r for r in load_registry() if r['framework'] == 'agentevolver')
first = next(iter_trajectories(run))
print(run['run_id'], 'expected training trajectories:', run['trajectories'])
print('First record keys:', sorted(first))
