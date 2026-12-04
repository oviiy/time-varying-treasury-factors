import os
for _v in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, swdgp, bt14, serial_suwang as ss
from concurrent.futures import ProcessPoolExecutor
def one(a):
    n,t,err,rep=a
    rng=np.random.default_rng(rep)
    # replicate swdgp but keep true F
    x=swdgp.simulate(n,t,err,seed=rep)
    # recover true F by regenerating
    rng=np.random.default_rng(rep); tt=t+swdgp.BURN; f=np.zeros((tt,2)); a_=np.array([.6,.3]); u=rng.standard_normal((tt,2))*np.sqrt(1-a_**2)
    for s in range(1,tt): f[s]=a_*f[s-1]+u[s]
    F=f[swdgp.BURN:]
    mu,sd=x.mean(0),x.std(0,ddof=1); xs=(x-mu)/sd
    p=1
    coef_true=np.full((n,1),{"iid":0.,"ar03":.3,"ar06":.6}[err])
    k=bt14.kernel(t,p,n,2.)
    out=[]
    Fc=F-F.mean(0)
    out.append(bt14.stat(xs,Fc,coef_true,k)["J"])                      # true F, true rho
    fs=bt14.factor_step(xs,2,p,"bt_wp")
    out.append(bt14.stat(xs,fs["f"],coef_true,k)["J"])                 # BT F, true rho
    out.append(bt14.stat(xs,fs["f"],fs["coef"],k)["J"])                # feasible
    fp,_=ss.pca_factors(xs,2)
    out.append(bt14.stat(xs,fp,fs["coef"],k)["J"])                     # PC F, est rho
    return out
if __name__=="__main__":
    for n,t in [(100,100),(200,200),(400,200)]:
        for err in ["iid","ar06"]:
            with ProcessPoolExecutor(4) as p: r=np.array(list(p.map(one,[(n,t,err,i) for i in range(200)])))
            print(n,t,err,"means [trueF,trueRho | BT F,trueRho | feasible | PC F]",r.mean(0).round(2),"sd",r.std(0).round(2),flush=True)
