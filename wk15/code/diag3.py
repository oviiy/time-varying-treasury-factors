import os
for _v in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, bt14, serial_suwang as ss
def parts(F,n,t,rho,rep):
    coef=np.full((n,1),rho); k=bt14.kernel(t,1,n,2.)
    z=ss.quasi_diff(np.repeat(F[:,None,:],n,1),coef)[:,0,:]   # same for all i
    T=z.shape[0]
    A=z.T@z; zz=np.einsum("tr,tq->trq",z,z); Al=np.einsum("st,srq->trq",k,zz)
    P=np.linalg.solve(Al,z[...,None])[...,0]
    C=(P@z.T)*k.T - z@np.linalg.solve(A,z.T)
    W=C.T@C; Pz=z@np.linalg.solve(A,z.T)
    bias=n*np.sum(np.diag(W)*np.diag(Pz))
    W0=W.copy(); np.fill_diagonal(W0,0); sd=np.sqrt(2*n*np.sum(W0**2))
    return bias/sd, n*np.trace(W)/sd
for n,t in [(100,100),(100,200),(200,200),(400,200),(100,400)]:
    rng=np.random.default_rng(0); F=rng.standard_normal((t,2))
    for rho in (0.,.6):
        tt=t+200; f=np.zeros((tt,2)); a=np.array([.6,.3]); uu=rng.standard_normal((tt,2))*np.sqrt(1-a**2)
        for s in range(1,tt): f[s]=a*f[s-1]+uu[s]
        Fa=f[200:]
        b1,_=parts(F,n,t,rho,0); b2,_=parts(Fa,n,t,rho,0)
        print(n,t,rho,"leverage bias/sd: F iid",round(b1,3)," F SW-AR",round(b2,3))
