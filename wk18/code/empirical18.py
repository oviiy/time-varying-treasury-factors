"""wk18 empirical: four countries, comparable panels (annual maturities 1-10y, N=10, month-end, raw yield levels).
US: GSW Svensson zeros (wk16 GSW17 file, 12..120m); UK: BoE GLC spot; Japan: MoF JGB par yields; Germany: Bundesbank
Svensson zeros. Samples: full, 1990-2007, 2010-2026 (where available). r = 3.
Tests: PSY original (Bartlett, h=(TN)^-1/5, l=ceil(.75T^1/3), simulated iid CV); D-score (c=2, l=pa) with
(a) PSY-style iid simulated CV and (b) dependent wild bootstrap (B=999)."""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import numpy as np, pandas as pd
import psyfast
from dscore_wild import stat_d, wild_test

DATA = HERE.parent / "data"; OUT = HERE.parent / "results"; R = 3; B = 999
MAT = [12 * k for k in range(1, 11)]


def load():
    us = pd.read_csv(os.path.join(os.environ.get("TVTF_RAW", "/mnt/project-files/wk16/data/raw"), "GSW17.csv")); us = us[["date"] + [str(m) for m in MAT]]
    uk = pd.read_csv(DATA / "UK12.csv")[["date"] + [str(m) for m in MAT]]
    jp = pd.read_csv(DATA / "JP10.csv"); de = pd.read_csv(DATA / "DE10.csv")
    out = {}
    for k, d in (("US", us), ("UK", uk), ("JP", jp), ("DE", de)):
        d = d.dropna(); d["date"] = pd.to_datetime(d.date); out[k] = d.set_index("date").sort_index()
    return out


def samples(P):
    S = {}
    for k, d in P.items():
        S[f"{k} 全样本 {d.index[0]:%Y-%m}–{d.index[-1]:%Y-%m}"] = d.to_numpy(float)
        for a, b in (("1990", "2007"), ("2010", "2026")):
            x = d.loc[a:b]
            if len(x) > 100: S[f"{k} {a}–{b}"] = x.to_numpy(float)
    return S


def psy0(X):
    return psyfast.stats(X, R, ["pa"])[0][0]


def nulls(a):
    T, N, seed = a
    rng = np.random.default_rng(seed); zp, zd = [], []
    for _ in range(B):
        X = rng.standard_normal((T, R)) @ rng.standard_normal((R, N)) + rng.standard_normal((T, N)); zp.append(psy0(X))
        Xr = np.cumsum(rng.standard_normal((T, R)), 0) @ rng.standard_normal((R, N)) + rng.standard_normal((T, N))
        zd.append(stat_d(np.diff(Xr, axis=0))[0][1])
    return np.array(zp), np.array(zd)


def one(item):
    name, X = item
    T, N = X.shape
    zp, zd = nulls((T, N, 2026 + T))
    z_psy = psy0(X); z_d = stat_d(np.diff(X, axis=0))[0][1]
    p_wild = wild_test(X, np.random.default_rng(7), B=B)[1]
    E = psyfast.residuals(X, R); eb = E.sum(1)
    return dict(sample=name, T=T, N=N, rho_avgresid=float(np.corrcoef(eb[:-1], eb[1:])[0, 1]),
                PSY=z_psy, p_PSY=(1 + np.sum(zp >= z_psy)) / (1 + B),
                Dscore=z_d, p_Dscore_sim=(1 + np.sum(zd >= z_d)) / (1 + B), p_Dscore_wild=p_wild)


if __name__ == "__main__":
    S = samples(load())
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        rows = list(pool.map(one, S.items()))
    df = pd.DataFrame(rows); df.to_csv(OUT / "empirical18.csv", index=False)
    pd.set_option("display.width", 250); print(df.round(3).to_string())
