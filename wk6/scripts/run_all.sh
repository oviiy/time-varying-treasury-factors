#!/bin/zsh
# Reproduce the week-6 results and rebuild the deck. Week-5 results are reused from wk5/ (rerun them with wk5's run_all.sh).
# Long steps resume where they stopped: run_grid.sh skips finished settings, sim_regime_break.py keeps a .partial.jsonl.
# Usage: zsh wk6/scripts/run_all.sh
cd "$(dirname "$0")"
LOG=../results/logs; mkdir -p $LOG
step() { local name=$1; shift; echo "[$(date '+%H:%M:%S')] $name"; "$@" > $LOG/$name.log 2>&1 || { echo "FAILED: $name (see $LOG/$name.log)"; exit 1; }; }

step grid            zsh run_grid.sh                # 32 first x restart settings, JKV and Treasury CMT, d = 3-5 (~9 h)
step pack_grid       python3 pack_results.py        # -> results/grid_scans.json
step grid_table      python3 grid_consistency.py    # results/grid_configs.csv
step sims            zsh run_sim.sh                 # planted break + no-break controls, 3 x 100 replications (~6 h)
step sim_same4       python3 sim_regime_break.py --setup break --resid same4 --reps 50 --jobs 10 --quick   # equal noise (~1.5 h)
step pack_sims       python3 pack_results.py        # -> results/sim_planted_break.json
step build_deck      python3 build_wk6_deck.py ../../wk5/treasury_pca.pptx ../treasury_pca.pptx
step build_notebook  python3 build_wk6_notebook.py
echo "[$(date '+%H:%M:%S')] done -> wk6/treasury_pca.pptx"
