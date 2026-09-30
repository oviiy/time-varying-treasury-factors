#!/bin/zsh
# Reproduce every week-4 result and rebuild the deck, one step at a time (steps run sequentially
# on purpose: running simulations concurrently exhausted memory once). Total: about 6-7 hours on 10 cores.
# Usage: zsh wk4/scripts/run_all.sh [--skip-sim]     (--skip-sim reuses the simulation CSVs)
cd "$(dirname "$0")"
LOG=../results/logs; mkdir -p $LOG
step() { local name=$1; shift; echo "[$(date '+%H:%M:%S')] $name"; "$@" > $LOG/$name.log 2>&1 || { echo "FAILED: $name (see $LOG/$name.log)"; exit 1; }; }

for t in ../tests/test_*.py; do python3 $t > /dev/null 2>&1 || { echo "FAILED test $t"; exit 1; }; done
echo "tests passed"

step verify_data_sources  python3 verify_data_sources.py            # needs internet
step headline_tests       python3 headline_tests.py
step jkv_scan             python3 run_multibreak.py --dataset jkv --ranks 3 4 5 --jobs 9
step jkv_scan_mw60        python3 run_multibreak.py --dataset jkv --ranks 3 --min-window 60 --jobs 9
step tsy_scan             python3 run_multibreak.py --dataset treasury --ranks 3 4 5 --jobs 9
step tsy_cmt_scan         python3 run_multibreak.py --dataset treasury_cmt --ranks 3 4 5 --jobs 9
step jkv_puzzle           python3 jkv_subsample_puzzle.py --jobs 9
step robustness_accepted  python3 robustness_accepted.py --jobs 9
if [[ "$1" != "--skip-sim" ]]; then
  rm -f ../results/sim_size_power.csv
  step sim_main           python3 sim_size_power.py --grid main --reps 500 --jobs 9
  step sim_extra          python3 sim_size_power.py --grid extra --reps 500 --jobs 9
  step sim_long_power     python3 sim_size_power.py --grid long_power --reps 500 --jobs 9
  step sim_short_t        python3 sim_size_power.py --grid short_t --reps 500 --jobs 9
  step sim_loading_draws  python3 sim_loading_draws.py --jobs 9
  step diag_matlab        python3 diag_matlab_alignment.py --jobs 9
fi
step sim_tables           python3 sim_tables.py

S1=$(mktemp -t deck1).pptx; S2=$(mktemp -t deck2).pptx; S3=$(mktemp -t deck3).pptx
step build_data_slides    python3 build_data_slides.py ../../wk3/cc/treasury_pca.pptx $S1
step build_wk4_section    python3 build_wk4_section.py $S1 $S2
step reorder_deck         python3 reorder_deck.py $S2 $S3
step refresh_old_slides   python3 refresh_old_slides.py $S3 ../treasury_pca.pptx   # add --date "..." to change the title date
rm -f $S1 $S2 $S3
step export_notes        python3 export_notes.py
step build_notebook      python3 build_notebook.py
step export_data_xlsx    python3 export_data_xlsx.py
echo "[$(date '+%H:%M:%S')] done -> wk4/treasury_pca.pptx"
