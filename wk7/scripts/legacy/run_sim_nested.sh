#!/bin/zsh
# Week 7, experiment 2 rerun: NSS fake data with ONE lambda1 shared by the regimes (3 factors nested in 4).
# The first run (free lambda, not nested) is archived in results/nss_free_lambda/. null3 is unchanged (three factors only) and kept.
cd "$(dirname "$0")/.."
for setup in break null4; do
  echo "[$(date '+%H:%M:%S')] $setup"
  python3 scripts/sim_regime_break.py --setup $setup --reps 100 --jobs 10 --quick
done
echo "[$(date '+%H:%M:%S')] nested sims done"
