import os
for _v in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, swdgp, bt15
from concurrent.futures import ProcessPoolExecutor
def one(a):
    n,t,err,rep=a
    x=swdgp.simulate(n,t,err,seed=rep); x=(x-x.mean(0))/x.std(0,ddof=1)
    o=bt15.test(x,2,0)
    return o["J"],o["Jc"]
if __name__=="__main__":
    reps=int(sys.argv[1]); sizes=[tuple(map(int,s.split("x"))) for s in sys.argv[2].split(",")]
    for n,t in sizes:
        for err in swdgp.ERRORS:
            with ProcessPoolExecutor(4) as p: r=np.array(list(p.map(one,[(n,t,err,i) for i in range(reps)])))
            print(n,t,f"{err:6s} J mean {r[:,0].mean():5.2f} rej {100*(r[:,0]>1.645).mean():5.1f} | Jc mean {r[:,1].mean():5.2f} sd {r[:,1].std():4.2f} rej {100*(r[:,1]>1.645).mean():5.1f}",flush=True)
