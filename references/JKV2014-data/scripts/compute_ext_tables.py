import os
import json
import numpy as np

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from jkv_lib import EXT_DATA_PATH, load_yields

resdir = os.path.join("..", "results", "ext")
_, ymd, _ = load_yields(EXT_DATA_PATH)

MAT_LABELS = ["3m", "1y", "3y", "5y", "10y"]
MAT_IDX = {"3m": 0, "1y": 3, "3y": 9, "5y": 11, "10y": 16}
HORIZONS = [1, 6, 12, 18, 24]
MODELS = ["sdfm", "dfm", "dns", "fsn"]


def idx(ym):
    return int(np.where(ymd == ym)[0][0])


TARGETS = np.arange(idx(199401), idx(202608) + 1)


def load_e(model):
    err = np.load(os.path.join(resdir, f"forecast_errors_{model}.npy"))
    out = {}
    for hi, h in enumerate(HORIZONS):
        e = []
        for t in TARGETS:
            o = t - h
            if idx(199201) <= o <= idx(202608) - 1:
                e.append(err[o - idx(199201), hi, :])
        out[h] = np.array(e)
    return out


E = {m: load_e(m) for m in MODELS}


def rmsfe_row(e, tsel=None):
    ee = e if tsel is None else e[tsel]
    return [float(np.sqrt(np.mean(ee[:, MAT_IDX[k]] ** 2))) for k in MAT_LABELS]


tabs = {"panelA": {}, "subperiods": {}}
tabs["panelA"] = {
    m: {str(h): rmsfe_row(E[m][h]) for h in HORIZONS} for m in MODELS
}

subs = {
    "1994-2009": (idx(199401), idx(200912) + 1),
    "2010-2026": (idx(201001), idx(202608) + 1),
    "1994-2026": (idx(199401), idx(202608) + 1),
}
for pname, (lo, hi) in subs.items():
    tsel = np.arange(lo, hi) - TARGETS[0]
    tabs["subperiods"][pname] = {
        m: {str(h): rmsfe_row(E[m][h], tsel) for h in HORIZONS} for m in MODELS
    }

# DM tests full window, Bartlett / NW(1994) bandwidth
T = len(TARGETS)
bw = int(4 * (T / 100) ** (2 / 9))


def nw_var(d):
    dm = d - d.mean()
    gam = np.correlate(dm, dm, "full")[len(d) - 1 :] / len(d)
    return gam[0] + 2 * np.sum((1 - np.arange(1, bw + 1) / (bw + 1)) * gam[1 : bw + 1])


tabs["dm"] = {}
for comp in ["dfm", "dns", "fsn"]:
    rows = {}
    for h in HORIZONS:
        rows[str(h)] = []
        for lab in MAT_LABELS:
            i = MAT_IDX[lab]
            d = E["sdfm"][h][:, i] ** 2 - E[comp][h][:, i] ** 2
            rows[str(h)].append(float(d.mean() / np.sqrt(nw_var(d) / T)))
    tabs["dm"][comp] = rows

tabs["meta"] = {
    "targets": f"{TARGETS[0]}:{ymd[TARGETS[0]]}..{TARGETS[-1]}:{ymd[TARGETS[-1]]}",
    "n_targets": int(T),
    "bandwidth": bw,
    "maturities": MAT_LABELS,
}

with open(os.path.join(resdir, "tables_ext.json"), "w") as fh:
    json.dump(tabs, fh, indent=1)

print("tables written:", os.path.join(resdir, "tables_ext.json"))
for comp in ["dfm", "dns", "fsn"]:
    print("\nDM vs", comp.upper())
    for h in HORIZONS:
        print(f"  h={h:2d} " + " ".join(f"{v:+.3f}" for v in tabs["dm"][comp][str(h)]))
