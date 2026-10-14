#!/bin/zsh
# Week-6 fake-data experiment (plan Section 4): planted 3 -> 4 factor break and two no-break controls.
# 199-draw screens without confirmation (--quick): a full 999 + 9,999 run would take ~1 day for 3 x 100 replications.
# Skips setups already in results/sim_planted_break.json (or still unpacked); pack with pack_results.py afterwards.
cd "$(dirname "$0")/../.."
have() { python3 -c "import json,sys,pathlib;p=pathlib.Path('wk6/results/sim_planted_break.json');sys.exit(0 if p.exists() and sys.argv[1] in json.loads(p.read_text()) else 1)" $1; }
for setup in break null3 null4; do
  key=${setup}_f0.5_mw60_restart60_quick
  { [[ -f wk6/results/simreg_jkv_$key.json ]] || have $key; } && continue
  echo "[$(date '+%H:%M:%S')] $setup"
  python3 wk6/scripts/sim_regime_break.py --setup $setup --reps 100 --jobs 10 --quick
done
echo "[$(date '+%H:%M:%S')] sim done"
