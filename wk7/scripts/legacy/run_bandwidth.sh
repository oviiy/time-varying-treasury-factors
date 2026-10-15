#!/bin/zsh
# Week 7, experiment 1: 60/60 break scan with two non-default bandwidth rules (silverman = wk6 results, reused).
# fixed_th 36: every window uses an effective bandwidth of 36 months; fixed_h 0.149: the full sample's h in every window.
cd "$(dirname "$0")/.."
JOBS=${JOBS:-5}  # half the 10 cores, lowest priority: the laptop stays usable
for ds in jkv treasury_cmt; do
  for mode in "fixed_th 36" "fixed_h 0.149"; do
    set -- ${=mode}
    echo "[$(date '+%H:%M:%S')] $ds $1 $2"
    nice -n 15 python3 scripts/run_multibreak.py --dataset $ds --ranks 3 4 5 --min-window 60 --restart-min-window 60 --jobs $JOBS --bw-mode $1 --bw-value $2
  done
done
echo "[$(date '+%H:%M:%S')] bandwidth scans done"
