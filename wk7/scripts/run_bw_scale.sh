#!/bin/zsh
# Week 7 (revised after review): compare Silverman's h with 0.5x and 1.5x Silverman, replacing the fixed T*h = 36 rule
# (invalid kernel normalisation for h > 0.5 in short windows) and fixed h = 0.149 (barely different from Silverman).
# Real-data 60/60 scans with the full 999 + 9,999 bootstrap, then the NSS simulations (same design as the Silverman runs).
# JOBS=5 of 10 cores at nice 15; every step resumes or is skipped if its output exists.
cd "$(dirname "$0")/.."
JOBS=${JOBS:-5}
for c in 0.5 1.5; do
  for ds in jkv treasury_cmt; do
    [[ -f results/multibreak_${ds}_d5_mw60_restart60_scale${c}.json ]] && continue
    echo "[$(date '+%H:%M:%S')] scan $ds scale $c"
    nice -n 15 python3 scripts/run_multibreak.py --dataset $ds --ranks 3 4 5 --min-window 60 --restart-min-window 60 \
      --jobs $JOBS --bw-mode scale --bw-value $c
  done
done
for c in 0.5 1.5; do
  for setup in null3 null4 break; do
    [[ -f results/simreg_jkv_${setup}_f0.5_mw60_restart60_scale${c}_quick.json ]] && continue
    echo "[$(date '+%H:%M:%S')] sim $setup scale $c"
    nice -n 15 python3 scripts/sim_regime_break.py --setup $setup --reps 100 --jobs $JOBS --quick --bw-mode scale --bw-value $c
  done
done
echo "[$(date '+%H:%M:%S')] scale runs done"
