"""Independent algebra/data checks for the monthly Su-Wang implementation.

These checks validate arithmetic and construction, not the test's empirical size.
"""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
from su_wang_monthly import kernel_matrices, fit, statistic, fixed_approximation

ROOT = Path(__file__).resolve().parents[1]


def main():
    rng = np.random.default_rng(741)
    t, n, rank = 45, 9, 3
    x = rng.normal(size=(t,n))
    h, k, conv = kernel_matrices(t,n)
    fitted = fit(x,rank,k)
    assert np.allclose(fitted['fixed_factors'].T@fitted['fixed_factors']/t, np.eye(rank))
    # Independent weighted-SVD reference for the eigenvalue-based implementation.
    for date in (0, t//2, t-1):
        weighted = x*np.sqrt(k[:,date,None])
        _, s, vt = np.linalg.svd(weighted,full_matrices=False)
        v=vt[:rank].T
        assert np.allclose(x[date]@v@v.T, fitted['common'][date],atol=1e-11)
        assert np.allclose(np.linalg.eigvalsh(fitted['loadings'][date].T@fitted['loadings'][date]),
                           np.sort(s[:rank]**2/t))
    # Check the closed form convolution against numerical integration.
    kernel = lambda z: .75*(1-z*z) if abs(z)<=1 else 0.
    for delta in [0., .25, .8, 1.5, 2.1]:
        a,b=max(-1,delta-1),min(1,delta+1)
        nodes,weights=np.polynomial.legendre.leggauss(10)
        direct=(b-a)/2*sum(w*kernel(v)*kernel(delta-v) for v,w in zip((a+b)/2+(b-a)/2*nodes,weights)) if a<b else 0.
        closed=(.6-.75*delta**2+.375*delta**3-(3/160)*delta**5) if delta<=2 else 0
        assert np.isclose(direct,closed,atol=1e-9)
    obs=statistic(x,fitted,h,k,conv)
    f=fitted['factors'];f0=fitted['fixed_factors'];e=x-fitted['common']
    sigma=f.T@f/t
    bias_sum=0.;variance_sum=0.
    for s in range(t):
        for date in range(t):
            for i in range(n):
                bias_sum += (k[s,date]*np.dot(f[s],f[date])-np.dot(f0[s],f0[date]))**2*e[s,i]**2
            if s != date:
                variance_sum += conv[s,date]**2*(f[s]@sigma@f[date])**2*np.dot(e[s],e[date])**2
    assert np.isclose(obs['bias'],np.sqrt(h)*bias_sum/(t*t*np.sqrt(n)),rtol=1e-11)
    assert np.isclose(obs['variance'],2*variance_sum/(t*t*n*h),rtol=1e-11)
    # Constant loading model gives exactly the same common component without noise.
    factors=rng.normal(size=(t,3));loadings=rng.normal(size=(n,3))
    constant=factors@loadings.T
    ff=fit(constant,3,k)
    assert np.max(np.abs(ff['common']-ff['fixed_common']))<1e-10
    # A time-varying three-factor representation can live in a FIXED four-factor space.
    u=np.linspace(0,1,t)
    extra=rng.normal(size=n)
    varying=constant + (u*factors[:,2])[:,None]*extra
    gaps=fixed_approximation(varying)
    assert gaps[0]['mean_squared_gap']>1e-6 and gaps[1]['mean_squared_gap']<1e-25
    # Check delivered panel independently of the data builder.
    panel=pd.read_csv(ROOT/'data/derived/monthly_yields_2006_2026.csv',parse_dates=['date'])
    assert panel.shape==(240,18) and not panel.isna().any().any()
    assert panel.date.dt.to_period('M').tolist()==list(pd.period_range('2006-09','2026-08',freq='M'))
    assert np.allclose(panel.m9,(panel.m6+panel.m12)/2,atol=1e-9)
    for m in (3,6):
        source=pd.read_csv(ROOT/f'data/raw/dgs{m}mo.csv',parse_dates=['observation_date']).set_index('observation_date')
        assert np.allclose(panel[f'm{m}'],source.loc[panel.date,f'DGS{m}MO'].to_numpy())
    manifest=json.loads((ROOT/'data/raw/manifest.json').read_text())
    for row in manifest:
        assert hashlib.sha256((ROOT/'data/raw'/row['file']).read_bytes()).hexdigest()==row['sha256']
    report={'passed':True,'checks':['weighted SVD equivalence','factor and loading normalization',
        'kernel convolution numerical integration','bias and variance explicit sums',
        'constant-space noiseless example','time-varying rank-three fixed-rank-four counterexample',
        '240 consecutive months and 17 complete yields','short-end interpolation and source equality',
        'raw source SHA-256 checks'],
        'scope':'Arithmetic and provenance checks; not statistical size validation or author-code replication.'}
    (ROOT/'results/validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
