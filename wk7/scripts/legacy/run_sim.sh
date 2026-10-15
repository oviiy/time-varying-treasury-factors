#!/bin/zsh
# Week 7, experiment 2 (+1b): Nelson-Siegel/Svensson fake data, planted 3 -> 4 break and two no-break controls, 100 reps each,
# same 199-draw screening as wk6 (--quick) so results compare with wk6; each rep also runs the full-sample test.
# Waits for the bandwidth scans to finish, then runs the full-sample bandwidth check.
cd "$(dirname "$0")/.."
until grep -q "bandwidth scans done" results/logs/bandwidth.log; do sleep 60; done
for setup in null3 null4 break; do
  echo "[$(date '+%H:%M:%S')] $setup"
  python3 scripts/sim_regime_break.py --setup $setup --reps 100 --jobs 10 --quick
done
echo "[$(date '+%H:%M:%S')] sims done"
python3 scripts/full_sample_bw.py
echo "[$(date '+%H:%M:%S')] full-sample bandwidth done"
