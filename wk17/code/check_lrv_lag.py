import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import sys; sys.path.insert(0,'.')
import numpy as np, dgp, psy
from concurrent.futures import ProcessPoolExecutor
T,R=240,3; M=None
def andrews(e):
    rho=np.clip(e[1:]@e[:-1]/(e[:-1]@e[:-1]),-.97,.97)
    a=4*rho**2/((1-rho)**2*(1+rho)**2)
    return int(np.ceil(1.1447*(a*len(e))**(1/3)))
def stat(X,mode):
    Tn,N=X.shape; E=psy.residuals(X,R); eps=E.sum(1)/np.sqrt(N); h=(Tn*N)**-.2
    l={'pa':int(np.ceil(.75*Tn**(1/3))),'and':andrews(eps),'match':int(Tn*h)}[mode]
    t=np.arange(Tn); K=psy.bartlett((t[:,None]-t[None,:])/(Tn*h)); Q=eps@K@eps/Tn; v=psy.lrv_bartlett(eps,l)
    return (Q-v)/(np.sqrt(2*psy.NU0*h)*v)
def task(a):
    global M
    ds,sc,rep=a
    if M is None: M=dgp.read_models()
    y,_=dgp.simulate(M[ds],sc,T,7_000_000+10_000*list(dgp.SCENARIOS).index(sc)+rep)
    return ds,sc,[stat(y,m) for m in ('pa','and','match')]
rng=np.random.default_rng(3)
cv={}
for N in (17,8):
    z=[]
    for b in range(300):
        X=rng.standard_normal((T,R))@rng.standard_normal((R,N))+rng.standard_normal((T,N)); z.append([stat(X,m) for m in ('pa','and','match')])
    cv[N]=np.quantile(np.array(z),.95,axis=0)
scs="null_ar06,null_ar09,null_arma11,null_meas,alt_load_ar06,alt_load_ar06_s1,alt_fac_ar06_s1".split(",")
tasks=[(ds,sc,r) for r in range(150) for sc in scs for ds in ("JKV17","Treasury8")]
with ProcessPoolExecutor(4) as p: out=list(p.map(task,tasks,chunksize=8))
import collections; acc=collections.defaultdict(list)
for ds,sc,z in out: acc[(sc,ds)].append(np.array(z)>cv[17 if ds=="JKV17" else 8])
print("sim-CV rejection %: [l=0.75T^1/3, Andrews AR(1), l=Th]")
for k in sorted(acc,key=lambda k:(scs.index(k[0]),k[1])): print(k, (np.mean(acc[k],0)*100).round(1))
