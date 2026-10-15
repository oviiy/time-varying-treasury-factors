#!/bin/zsh
# Reproduce every week-7 result, then rebuild the deck and the notebook. Week-5/6 results are reused from wk5/ and wk6/.
# Gentle on the laptop: JOBS=5 workers (half of 10 cores) at nice 15; override with JOBS=3 zsh run_all.sh.
# Long steps resume where they stopped (simulations append every replication to a .partial.jsonl).
# Usage: zsh wk7/scripts/run_all.sh
cd "$(dirname "$0")"
export JOBS=${JOBS:-5}
LOG=../results/logs; mkdir -p $LOG
step() { local name=$1; shift; echo "[$(date '+%H:%M:%S')] $name"; "$@" > $LOG/$name.log 2>&1 || { echo "FAILED: $name (see $LOG/$name.log)"; exit 1; }; }
sim() { nice -n 15 python3 sim_regime_break.py --reps 100 --jobs $JOBS "$@"; }   # the real-data test (999 + 9,999 draws), ~5-7 h for all four

step audit         python3 bandwidth_audit.py                 # T*h of every week-6 window test
step bw_scans      zsh run_bw_scale.sh                        # 0.5x / 1.5x Silverman: 12 real scans, then 6 simulations (~1.5 h)
step bw_compare    python3 bw_compare.py                      # dates under the three rules
step full_sample   nice -n 15 python3 full_sample_bw.py       # full-sample test at four bandwidths, 9,999 draws
for setup in null3 null4 break; do step "sim_${setup}_silverman" sim --setup $setup; done   # Svensson fake data, Silverman
step sim_same4     sim --setup break --resid same4            # equal noise in both regimes
# reruns stored Silverman replications with early stopping; meaningful against runs made with the full bootstrap
step verify_stop   nice -n 15 python3 verify_early_stop.py $JOBS
step regress       zsh -c 'nice -n 15 python3 run_multibreak.py --dataset jkv --ranks 4 --min-window 60 --restart-min-window 60 --jobs $JOBS && mv ../results/multibreak_jkv_d4_mw60_restart60.json ../results/regress_jkv_d4_silverman.json'
step check         python3 check_runs.py                      # acceptance: everything complete, wk6 reproduced
step sim_summary   python3 sim_summary.py
step build_deck    python3 build_wk7_deck.py ../../wk6/treasury_pca.pptx ../treasury_pca.pptx
step build_nb      python3 build_wk7_notebook.py
echo "[$(date '+%H:%M:%S')] done -> wk7/treasury_pca.pptx"
