from pathlib import Path
import json

path = Path("runs/te2_easy_fault")
traj_files = list(path.rglob("*trajectory*.jsonl"))
print(f"Found {len(traj_files)} trajectory files")
if traj_files:
    rows = [json.loads(line) for line in traj_files[0].read_text().splitlines() if line.strip()]
    print(rows[0].keys())
