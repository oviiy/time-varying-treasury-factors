import os
for _v in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, swdgp, bt15, su_wang_monthly as sw
from concurrent.futures import ProcessPoolExecutor
def one(a):
    n,t,err,alt,b,rep=a
    x=swdgp.simulate(n,t,err,alt=alt,b=b,seed=rep); x=(x-x.mean(0))/x.std(0,ddof=1)
    o=bt15.test(x,2,0)
    h,k,c=sw.kernel_matrices(t,n); j=sw.statistic(x,sw.fit(x,2,k),h,k,c)["J"]
    return o["Jc"], j
if __name__=="__main__":
    n,t=100,100
    for err in ["iid","ar06"]:
      for alt,bs in [("break",[.05,.1,.2]),("smooth",[.25,.5,1.]),("multi",[.1,.2,.4]),("smooth2",[.1,.2,.4])]:
        for b in bs:
            with ProcessPoolExecutor(4) as p: r=np.array(list(p.map(one,[(n,t,err,alt,b,i) for i in range(100)])))
            print(err,alt,b,f"Jc rej {100*(r[:,0]>1.645).mean():5.1f}  SW J mean {r[:,1].mean():6.2f} rej {100*(r[:,1]>1.645).mean():5.1f}",flush=True)
