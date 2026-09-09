import os
import numpy as np

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from jkv_lib import load_yields, MATURITIES

res = os.path.join("..", "results")
_, ymd, y = load_yields()

ORIGIN_FIRST = 264
HORIZONS = [1, 6, 12, 18, 24]
TARGETS = np.arange(288, 480)
MAT_IDX = {"3m": 0, "1y": 3, "3y": 9, "5y": 11, "10y": 16}


def get_errors(model):
    err = np.load(os.path.join(res, f"forecast_errors_{model}.npy"))  # origin x h x N
    out = {}
    for hi, h in enumerate(HORIZONS):
        # target month t corresponds to origin t - h
        e = np.full((len(TARGETS), y.shape[1]), np.nan)
        for ti, t in enumerate(TARGETS):
            o = t - h
            if ORIGIN_FIRST <= o <= 478:
                e[ti] = err[o - ORIGIN_FIRST, hi, :]
        out[h] = e
    return out


def rmsfe(e):
    return np.sqrt(np.nanmean(e**2, axis=0))


models = ["sdfm", "dfm", "dns", "fsn"]
errors = {m: get_errors(m) for m in models}

panel_rows = []
for model in models:
    row = []
    for h in HORIZONS:
        r = rmsfe(errors[model][h])
        row.append([r[MAT_IDX[k]] for k in ["3m", "1y", "3y", "5y", "10y"]])
    panel_rows.append((model, row))

print("=== Panel A: RMSFE 1994-2009 (target months) ===")
for model, rows in panel_rows:
    print(model)
    for hi, h in enumerate(HORIZONS):
        print(f"  h={h:2d}  " + "  ".join(f"{v:.3f}" for v in rows[hi]))

print("\n=== Paper Table V Panel A (SDFM) ===")
paper_sdfm = [
    [0.314, 0.274, 0.321, 0.314, 0.304],
    [0.956, 1.009, 0.959, 0.869, 0.678],
    [1.615, 1.628, 1.426, 1.243, 0.939],
    [2.096, 2.068, 1.758, 1.507, 1.101],
    [2.438, 2.396, 2.026, 1.734, 1.275],
]
for hi, h in enumerate(HORIZONS):
    print(f"  h={h:2d}  " + "  ".join(f"{v:.3f}" for v in paper_sdfm[hi]))

# subperiods
print("\n=== Panel B subperiod RMSFEs ===")
periods = {
    "1994-1998": np.arange(288, 348),
    "1999-2003": np.arange(348, 408),
    "2004-2009": np.arange(408, 480),
}
for model, rows in panel_rows:
    print(model)
    for pname, tidx in periods.items():
        out = []
        for h in HORIZONS:
            r = np.sqrt(np.mean(errors[model][h][tidx - 288] ** 2, axis=0))
            out.append([r[MAT_IDX[k]] for k in ["3m", "1y", "3y", "5y", "10y"]])
        print(f"  {pname}")
        for hi, h in enumerate(HORIZONS):
            print(f"    h={h:2d}  " + "  ".join(f"{v:.3f}" for v in out[hi]))

# DM tests
print("\n=== DM tests (SDFM - competitor), 1994-2009 ===")
T = len(TARGETS)
bw = int(4 * (T / 100) ** (2 / 9))


def nw_var(d):
    d = d - d.mean()
    gam = np.correlate(d, d, "full")[len(d) - 1 :] / len(d)
    v = gam[0] + 2 * np.sum((1 - np.arange(1, bw + 1) / (bw + 1)) * gam[1 : bw + 1])
    return v


for comp in ["dfm", "dns", "fsn"]:
    print(f"against {comp.upper()}")
    for hi, h in enumerate(HORIZONS):
        vals = []
        for lab, i in MAT_IDX.items():
            eS = errors["sdfm"][h][:, i]
            eC = errors[comp][h][:, i]
            d = eS**2 - eC**2
            stat = d.mean() / np.sqrt(nw_var(d) / T)
            vals.append(f"{stat:+.3f}")
        print(f"  h={h:2d}  " + "  ".join(vals))

print("\n=== Paper Table VI (SDFM vs competitors) ===")
paper_dm = {
    "dfm": [
        [-3.168, 2.738, 2.043, -2.250, 2.715],
        [-1.174, 2.298, 1.390, -1.549, -0.190],
        [0.685, 1.332, 0.723, -1.736, -0.970],
        [1.431, 0.092, -0.622, -2.878, -2.381],
        [1.176, -1.037, -2.011, -4.287, -4.161],
    ],
    "dns": [
        [-2.369, 0.910, -0.152, -2.321, 1.148],
        [-2.126, 1.110, -1.160, -2.222, -0.852],
        [-2.374, 0.713, -1.403, -2.040, -1.576],
        [-2.962, 0.282, -1.906, -2.439, -2.553],
        [-3.911, -0.311, -2.653, -3.281, -3.972],
    ],
    "fsn": [
        [-1.290, 0.810, 0.951, 0.608, 0.703],
        [-0.364, 0.900, 0.201, -0.630, -1.113],
        [-1.269, 0.481, -0.309, -0.974, -1.417],
        [-2.227, -0.181, -1.412, -2.099, -2.314],
        [-2.937, -0.614, -2.440, -3.102, -3.269],
    ],
}
for comp in ["dfm", "dns", "fsn"]:
    print(comp)
    for hi, h in enumerate(HORIZONS):
        print(f"  h={h:2d}  " + "  ".join(f"{v:.3f}" for v in paper_dm[comp][hi]))
