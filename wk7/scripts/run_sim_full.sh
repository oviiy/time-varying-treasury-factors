#!/bin/zsh
# Week 7 (final): the four Silverman simulations with exactly the real-data scan test -- 999-draw screen, 9,999-draw
# confirmation, add-one p < 1% -- as the advisor asked ("the same detection method", compared against 1%). Replaces the
# 199-draw (--quick) runs, whose effective per-window level was 0.5%. Early stopping leaves every decision unchanged.
# JOBS=5 of 10 cores at nice 15; resumes from the .partial.jsonl files.
cd "$(dirname "$0")/.."
JOBS=${JOBS:-5}
for args in "--setup null3" "--setup null4" "--setup break" "--setup break --resid same4"; do
  echo "[$(date '+%H:%M:%S')] sim $args"
  nice -n 15 python3 scripts/sim_regime_break.py ${=args} --reps 100 --jobs $JOBS
done
echo "[$(date '+%H:%M:%S')] full sims done"
