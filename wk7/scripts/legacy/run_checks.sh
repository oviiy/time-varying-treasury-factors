#!/bin/zsh
# Waits for the sims and full-sample runs, then runs the wk6 regression (default bandwidth must reproduce wk6) and the acceptance check.
cd "$(dirname "$0")/.."
until grep -q "full-sample bandwidth done" results/logs/sim.log; do sleep 60; done
mkdir -p results/regress && python3 - <<'P'
import subprocess, shutil, sys
subprocess.run([sys.executable, "scripts/run_multibreak.py", "--dataset", "jkv", "--ranks", "4", "--min-window", "60",
                "--restart-min-window", "60", "--jobs", "10"], check=True)
shutil.move("results/multibreak_jkv_d4_mw60_restart60.json", "results/regress_jkv_d4_silverman.json")
P
python3 scripts/check_runs.py > results/logs/check_runs.log 2>&1; echo "exit $?" >> results/logs/check_runs.log
echo "[$(date '+%H:%M:%S')] checks done" >> results/logs/check_runs.log
