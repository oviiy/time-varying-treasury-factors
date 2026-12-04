cd /home/user/wk15/code
while pgrep -f "sim15.py size" > /dev/null; do sleep 20; done
set -x
python3 sim15.py power --reps 500
python3 sim15.py faciid --reps 300
python3 sim_yield15.py --reps 200
python3 sim15.py boot100 --reps 200
python3 sim15.py swboot --reps 200
python3 sim15.py boot200 --reps 150
echo QUEUE DONE
