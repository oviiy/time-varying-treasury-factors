#!/bin/zsh
# Week 7, experiment 1 step 5 (advisor: "use the simulation to see which bandwidth to use"): size and power of the scan under
# the two non-default bandwidth rules, on the nested NSS fake data. Silverman is the run_sim_nested.sh result.
cd "$(dirname "$0")/.."
until grep -q "nested sims done" results/logs/sim_nested.log; do sleep 60; done
for rule in "fixed_th 36" "fixed_h 0.149"; do
  set -- ${=rule}
  for setup in null3 null4 break; do
    echo "[$(date '+%H:%M:%S')] $setup $1 $2"
    python3 scripts/sim_regime_break.py --setup $setup --reps 100 --jobs 10 --quick --bw-mode $1 --bw-value $2
  done
done
echo "[$(date '+%H:%M:%S')] bandwidth sims done"
