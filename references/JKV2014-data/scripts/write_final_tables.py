"""Write final Section 3.6 replication tables (paper vs ours)."""

import os
import json
import numpy as np

os.chdir(os.path.dirname(os.path.abspath(__file__)))

res = os.path.join("..", "results")
MAT_IDX = {"3m": 0, "1y": 3, "3y": 9, "5y": 11, "10y": 16}
HORIZONS = [1, 6, 12, 18, 24]
TARGETS = np.arange(288, 480)


def load_e(model, demean=False):
    fname = f"forecast_errors_{model}_d.npy" if demean else f"forecast_errors_{model}.npy"
    err = np.load(os.path.join(res, fname))
    out = {}
    for hi, h in enumerate(HORIZONS):
        e = []
        for t in TARGETS:
            o = t - h
            if 264 <= o <= 478:
                e.append(err[o - 264, hi, :])
        out[h] = np.array(e)
    return out


def target_subset(tlo, nsub):
    return np.arange(tlo, tlo + nsub)


paper_a = {
    "sdfm": [
        [0.314, 0.274, 0.321, 0.314, 0.304],
        [0.956, 1.009, 0.959, 0.869, 0.678],
        [1.615, 1.628, 1.426, 1.243, 0.939],
        [2.096, 2.068, 1.758, 1.507, 1.101],
        [2.438, 2.396, 2.026, 1.734, 1.275],
    ],
    "dfm": [
        [0.328, 0.273, 0.320, 0.315, 0.300],
        [0.959, 1.008, 0.958, 0.871, 0.679],
        [1.614, 1.626, 1.426, 1.246, 0.943],
        [2.094, 2.067, 1.759, 1.512, 1.110],
        [2.435, 2.397, 2.028, 1.741, 1.288],
    ],
    "dns": [
        [0.347, 0.271, 0.321, 0.319, 0.293],
        [0.998, 1.004, 0.965, 0.878, 0.696],
        [1.671, 1.622, 1.440, 1.259, 0.981],
        [2.166, 2.064, 1.781, 1.532, 1.169],
        [2.526, 2.400, 2.061, 1.772, 1.367],
    ],
    "fsn": [
        [0.379, 0.265, 0.316, 0.310, 0.295],
        [0.969, 0.989, 0.953, 0.886, 0.721],
        [1.665, 1.614, 1.437, 1.281, 1.010],
        [2.183, 2.073, 1.803, 1.581, 1.205],
        [2.553, 2.414, 2.091, 1.827, 1.393],
    ],
}

paper_b_sdfm = {
    "1994-1998": [
        [0.153, 0.252, 0.279, 0.290, 0.311],
        [0.483, 0.715, 0.783, 0.798, 0.771],
        [0.758, 0.940, 1.013, 1.035, 1.005],
        [0.850, 0.949, 0.999, 1.032, 0.999],
        [0.938, 0.968, 0.961, 0.992, 0.937],
    ],
    "1999-2003": [
        [0.280, 0.300, 0.352, 0.343, 0.298],
        [1.112, 1.216, 1.084, 0.949, 0.673],
        [1.932, 2.020, 1.666, 1.399, 0.974],
        [2.493, 2.548, 2.056, 1.703, 1.186],
        [2.877, 2.931, 2.397, 2.010, 1.469],
    ],
    "2004-2009": [
        [0.422, 0.268, 0.326, 0.307, 0.303],
        [1.101, 1.028, 0.979, 0.855, 0.595],
        [1.836, 1.711, 1.502, 1.262, 0.848],
        [2.437, 2.289, 1.972, 1.658, 1.108],
        [2.866, 2.714, 2.321, 1.957, 1.345],
    ],
}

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

eS = load_e("sdfm")
eSd = load_e("sdfm", demean=True)
eC = {m: load_e(m) for m in ["dfm", "dns", "fsn"]}

lines = []
lines.append("# SDFM replication: Section 3.6 forecasting results")
lines.append("")
lines.append("Data: CRSP unsmoothed Fama-Bliss zero yields, 1970:01-2009:12, "
             "N = 17 maturities. Expanding-window ML estimation at every origin "
             "month from 1992:01 to 2009:11; RMSFEs evaluated for target months "
             "1994:01-2009:12.")


def fmt_row(row):
    return "| " + " | ".join(f"{v:.3f}" for v in row) + " |"


# Panel A
labels = ["3m", "1y", "3y", "5y", "10y"]
lines.append("")
lines.append("## Table V Panel A: RMSFE, 1994-2009 (SDFM)")
lines.append("")
lines.append("| h | maturity | paper | ours (joint intercept) | ours (demeaned) |")
lines.append("|---|----------|-------|------------------------|-----------------|")
for hi, h in enumerate(HORIZONS):
    for j, lab in enumerate(labels):
        ours = np.sqrt(np.mean(eS[h][:, MAT_IDX[lab]] ** 2))
        oursd = np.sqrt(np.mean(eSd[h][:, MAT_IDX[lab]] ** 2))
        lines.append(
            f"| {h} | {lab} | {paper_a['sdfm'][hi][j]:.3f} | "
            f"{ours:.3f} | {oursd:.3f} |"
        )

# Other models, single variant
for model in ["dfm", "dns", "fsn"]:
    lines.append("")
    lines.append(f"## Table V Panel A: RMSFE 1994-2009 ({model.upper()}, ours vs paper)")
    lines.append("")
    lines.append("| h | maturity | paper | ours |")
    lines.append("|---|----------|-------|------|")
    for hi, h in enumerate(HORIZONS):
        for j, lab in enumerate(labels):
            ours = np.sqrt(np.mean(eC[model][h][:, MAT_IDX[lab]] ** 2))
            lines.append(
                f"| {h} | {lab} | {paper_a[model][hi][j]:.3f} | {ours:.3f} |"
            )

# Panel B SDFM
lines.append("")
lines.append("## Table V Panel B: SDFM RMSFE by subperiod (target months)")
lines.append("")
for pname, rows in paper_b_sdfm.items():
    tlo = {"1994-1998": 288, "1999-2003": 348, "2004-2009": 408}[pname]
    nsub = {"1994-1998": 60, "1999-2003": 60, "2004-2009": 72}[pname]
    tidx = target_subset(tlo, nsub) - 288
    lines.append(f"### {pname}")
    lines.append("")
    lines.append("| h | maturity | paper | ours (joint intercept) | ours (demeaned) |")
    lines.append("|---|----------|-------|------------------------|-----------------|")
    for hi, h in enumerate(HORIZONS):
        for j, lab in enumerate(labels):
            ours = np.sqrt(np.mean(eS[h][tidx, MAT_IDX[lab]] ** 2))
            oursd = np.sqrt(np.mean(eSd[h][tidx, MAT_IDX[lab]] ** 2))
            lines.append(
                f"| {h} | {lab} | {rows[hi][j]:.3f} | {ours:.3f} | {oursd:.3f} |"
            )

# DM table (joint intercept variant, main)
lines.append("")
lines.append("## Table VI: Diebold-Mariano tests of SDFM vs alternatives, "
             "1994-2009 (ours, joint-intercept variant; paper in parentheses)")
lines.append("")
for comp in ["dfm", "dns", "fsn"]:
    lines.append(f"### vs {comp.upper()}")
    lines.append("")
    lines.append("| h | 3m | 1y | 3y | 5y | 10y |")
    lines.append("|---|----|----|----|----|-----|")
    T = len(TARGETS)
    bw = int(4 * (T / 100) ** (2 / 9))

    def nw_var(d):
        dm = d - d.mean()
        gam = np.correlate(dm, dm, "full")[len(d) - 1 :] / len(d)
        return gam[0] + 2 * np.sum(
            (1 - np.arange(1, bw + 1) / (bw + 1)) * gam[1 : bw + 1]
        )

    for hi, h in enumerate(HORIZONS):
        vals = []
        for lab in labels:
            d = eS[h][:, MAT_IDX[lab]] ** 2 - eC[comp][h][:, MAT_IDX[lab]] ** 2
            vals.append(d.mean() / np.sqrt(nw_var(d) / T))
        cell = " | ".join(
            f"{v:+.3f} ({p:+.3f})" for v, p in zip(vals, paper_dm[comp][hi])
        )
        lines.append(f"| {h} | {cell} |")

out_md = os.path.join(res, "sdfm_replication_tables.md")
with open(out_md, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines))
print("wrote", out_md)
