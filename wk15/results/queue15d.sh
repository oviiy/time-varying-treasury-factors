cd /home/user/wk15/code
set -x

python3 sim15.py swboot --reps 100
python3 sim15.py boot200 --reps 100
echo QUEUE DONE
