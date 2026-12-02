Copies of `Claude/code/dgp.py` (the DGP, with the `alt_load_iid` scenario from sync11) and
`Claude/code/serial_suwang.py` from the earlier Claude workspace, which is not tracked in git.
The only change is `ROOT` (one directory deeper). The wk14 code imports these copies, so wk14 runs
from a fresh clone; results are identical to running against `Claude/code/`.
