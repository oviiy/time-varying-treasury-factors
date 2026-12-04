cd /home/user/wk15/code
set -x
python3 sim15.py size --reps 500
python3 sim15.py power --reps 500
python3 sim15.py boot100 --reps 300
python3 sim_yield15.py --reps 200
python3 sim15.py swboot --reps 200
python3 sim15.py boot200 --reps 200
echo QUEUE DONE
