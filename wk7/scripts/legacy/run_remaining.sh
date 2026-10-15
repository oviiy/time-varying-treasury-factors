#!/bin/zsh
# Week 7: the simulations still to run, gentle on the laptop: half the cores (JOBS=5 of 10) at the lowest priority (nice 15),
# with the early-stopped bootstrap (identical decisions, see verify_early_stop.py). Every replication is appended to a
# .partial.jsonl, so rerunning this script resumes where it stopped.
cd "$(dirname "$0")/.."
JOBS=${JOBS:-5}
run() { echo "[$(date '+%H:%M:%S')] $*"; nice -n 15 python3 scripts/sim_regime_break.py --reps 100 --jobs $JOBS --quick "$@"; }
run --setup break --resid same4                                   # equal noise in both regimes: is d = 4's rejection the noise?
for rule in "fixed_th 36" "fixed_h 0.149"; do                       # advisor: choose the bandwidth by simulation
  set -- ${=rule}
  for setup in null3 null4 break; do run --setup $setup --bw-mode $1 --bw-value $2; done
done
echo "[$(date '+%H:%M:%S')] remaining sims done"
