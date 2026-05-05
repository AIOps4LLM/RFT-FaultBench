from pathlib import Path
import json

path = Path("sample_runs/normal/normal_reference_run/exports/openrlhf_train_train_step.jsonl")
rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
print(f"Loaded {len(rows)} train-step records")
print(rows[0].keys())
