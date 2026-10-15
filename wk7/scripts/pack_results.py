"""Merge the per-run result files into the two packed files (see packed.py), check, then delete the per-run files.

results/multibreak_<key>.json -> results/grid_scans.json[<key>]
results/simreg_jkv_<key>.json -> results/sim_planted_break.json[<key>]
Existing entries are kept; a per-run file replaces the entry with the same key. Checkpoints (*.partial.jsonl) are
removed once their final file is packed.

Usage: python3 pack_results.py
"""
import json

from packed import GRID, R, SIMS


def pack(target, prefix):
    data = json.loads(target.read_text()) if target.exists() else {}
    files = sorted(R.glob(f"{prefix}*.json"))
    for f in files:
        data[f.name[len(prefix):-len(".json")]] = json.loads(f.read_text())
    if not files:
        return 0
    target.write_text(json.dumps(data, indent=1))
    back = json.loads(target.read_text())
    for f in files:  # delete only what round-trips exactly
        assert back[f.name[len(prefix):-len(".json")]] == json.loads(f.read_text()), f.name
        f.unlink()
        cp = f.with_name(f.name[:-len(".json")] + ".partial.jsonl")
        if cp.exists():
            cp.unlink()
    return len(files)


if __name__ == "__main__":
    print("grid:", pack(GRID, "multibreak_"), "files ->", GRID.name)
    print("sims:", pack(SIMS, "simreg_jkv_"), "files ->", SIMS.name)
