"""Example: stream the first TRL run's original step telemetry."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from load_dataset import load_registry, iter_steps

run = next(r for r in load_registry() if r['framework'] == 'trl')
steps = list(iter_steps(run))
print(run['run_id'], 'steps:', len(steps))
print('First record keys:', sorted(steps[0]))
