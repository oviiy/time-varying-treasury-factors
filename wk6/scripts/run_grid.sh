#!/bin/zsh
# Week-6 robustness grid: first window x restart window x dataset, all ranks, alpha = 1%.
# Skips settings already in results/grid_scans.json (or still unpacked); pack with pack_results.py afterwards.
# Usage: zsh wk6/scripts/run_grid.sh
cd "$(dirname "$0")/../.."
have() { python3 -c "import json,sys,pathlib;p=pathlib.Path('wk6/results/grid_scans.json');sys.exit(0 if p.exists() and sys.argv[1] in json.loads(p.read_text()) else 1)" $1; }
for ds in ${=GRID_DATASETS:-jkv treasury_cmt}; do
  for mw in 60 24 36 100; do
    for rs in 24 12 36 60; do
      key=${ds}_d5_mw${mw}_restart${rs}
      { [[ -f wk6/results/multibreak_$key.json ]] || have $key; } && continue
      echo "[$(date '+%H:%M:%S')] $ds mw=$mw restart=$rs"
      python3 wk6/scripts/run_multibreak.py --dataset $ds --ranks 3 4 5 --min-window $mw --restart-min-window $rs --jobs 8
    done
  done
done
echo "[$(date '+%H:%M:%S')] grid done"
