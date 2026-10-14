"""Week-6 results live in two packed files instead of one file per run:

results/grid_scans.json        every break-scan run, keyed "{dataset}_d{d}_mw{mw}_restart{rs}" (written by
                               run_multibreak.py as results/multibreak_<key>.json, then merged by pack_results.py)
results/sim_planted_break.json every planted-break simulation, keyed "{setup}_f0.5_mw60_restart60[_same4]_quick"
                               (written by sim_regime_break.py as results/simreg_jkv_<key>.json, then merged)
"""
import json
from functools import lru_cache

from wk4_common import WK4

R = WK4 / "results"
GRID, SIMS = R / "grid_scans.json", R / "sim_planted_break.json"


@lru_cache(maxsize=None)
def _load(path):
    return json.loads(path.read_text()) if path.exists() else {}


def scan(ds, d, mw, rs):
    return _load(GRID)[f"{ds}_d{d}_mw{mw}_restart{rs}"]


def scan_keys():
    return sorted(_load(GRID))


def sim(key):
    return _load(SIMS)[key]
