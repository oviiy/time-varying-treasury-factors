import os
for _v in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, swdgp, bt14, su_wang_monthly as sw
from concurrent.futures import ProcessPoolExecutor
def one(a):
    n,t,err,rep,hm=a
    x=swdgp.simulate(n,t,err,seed=rep); x=(x-x.mean(0))/x.std(0,ddof=1)
    o=bt14.test(x,2,0,1,factors="bt_wp",asymptotic=True,hmult=hm)
    h,k,c=sw.kernel_matrices(t,n); j=sw.statistic(x,sw.fit(x,2,k),h,k,c)["J"]
    return o["stat"], j
if __name__=="__main__":
    reps=int(sys.argv[1]); hm=float(sys.argv[2])
    for n,t in [(100,100),(200,200)]:
        for err in swdgp.ERRORS:
            with ProcessPoolExecutor(4) as p: r=np.array(list(p.map(one,[(n,t,err,i,hm) for i in range(reps)])))
            print(n,t,f"{err:6s} BT mean {r[:,0].mean():5.2f} sd {r[:,0].std():4.2f} rej {100*(r[:,0]>1.645).mean():5.1f} | SW mean {r[:,1].mean():7.2f} rej {100*(r[:,1]>1.645).mean():5.1f}",flush=True)
