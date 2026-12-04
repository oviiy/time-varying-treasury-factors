import os
for _v in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, bt14, serial_suwang as ss
from concurrent.futures import ProcessPoolExecutor
n,t=100,200
def one(rep):
    rng=np.random.default_rng(rep)
    F=rng.standard_normal((t,2)); lam=np.random.default_rng(1).standard_normal((n,2))
    u=rng.standard_normal((t,n)); x=F@lam.T+u
    coef=np.zeros((n,1)); k=bt14.kernel(t,1,n,2.)
    S=bt14.stat(x,F,coef,k)
    # recompute parts
    xt=ss.quasi_diff(x,coef); z=ss.quasi_diff(np.repeat(F[:,None,:],n,1),coef)
    J=S["J"]
    # numerator with true u (not uhat)
    return J
if __name__=="__main__":
    with ProcessPoolExecutor(4) as p: r=np.array(list(p.map(one,range(400))))
    print("iid, F iid, true F: mean J",r.mean().round(3),"sd",r.std().round(3), "rej",(r>1.645).mean())
