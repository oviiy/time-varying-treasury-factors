set -x
python3 code/run_wk14.py --tag main --reps 200 --jobs 4 --scenarios alt_fac_ar03,alt_fac_ar06_s1,alt_load_ar06,alt_load_ar06_s025,alt_load_ar06_s075,alt_load_ar06_s1,alt_load_hetero_s075,alt_load_vol_s1,null_ar06,null_ar09,null_ar2,null_arma11,null_cross_ar06,null_crosschg_ar06,null_hetero,null_iid,null_meas,null_r4_ar06,null_r4_iid,null_vol15_ar03,null_volslope_ar03,null_volslope_ar06 --methods bt_wp+std
python3 code/empirical14.py --methods bt_wp --boot 499 --jobs 4 --bandwidth > results/empirical14.log 2>&1
python3 code/run_wk14.py --tag asy --reps 200 --jobs 4 --scenarios alt_fac_ar03,alt_fac_ar06_s1,alt_load_ar06,alt_load_ar06_s025,alt_load_ar06_s075,alt_load_ar06_s1,alt_load_hetero_s075,alt_load_vol_s1,null_ar06,null_ar09,null_ar2,null_arma11,null_cross_ar06,null_crosschg_ar06,null_hetero,null_iid,null_meas,null_r4_ar06,null_r4_iid,null_vol15_ar03,null_volslope_ar03,null_volslope_ar06 --methods bt_wp+asy
python3 code/run_wk14.py --tag rmis --reps 100 --jobs 4 --rank-shift 1 --scenarios null_ar06,null_iid,alt_load_ar06 --methods bt_wp+std
python3 code/run_wk14.py --tag rmis --reps 100 --jobs 4 --rank-shift -1 --scenarios null_r4_ar06,null_r4_iid --methods bt_wp+std
python3 code/run_wk14.py --tag loo --reps 100 --jobs 4 --datasets Treasury8 --scenarios null_volslope_ar03,null_volslope_ar06,null_ar06,alt_load_ar06,alt_load_vol_s1,alt_load_ar06_s075 --methods bt_wp+loo+std
python3 code/run_wk14.py --tag cmp --reps 100 --jobs 4 --scenarios null_ar06,null_iid,null_volslope_ar03,null_volslope_ar06,null_vol15_ar03,null_meas,null_arma11,null_r4_iid,alt_load_ar06,alt_load_vol_s1,alt_load_ar06_s075 --methods pca+std,bt_ar+std
echo QUEUE DONE
