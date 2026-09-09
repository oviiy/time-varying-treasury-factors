"""Correlation of month-over-month yield CHANGES, per maturity, between the
GSW+FRED month-end panel and the JKV2014 CRSP Fama-Bliss data,
1980:01-2009:12."""

import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MATURITIES = np.array(
    [3, 6, 9, 12, 15, 18, 21, 24, 30, 36, 48, 60, 72, 84, 96, 108, 120],
    dtype=int,
)
MCOLS = [str(int(m)) for m in MATURITIES]

NEW_FILE = os.path.join(ROOT, "GSW_FRED_80-2608.csv")
FB_FILE = os.path.join(ROOT, "UnsmFB_70-09.csv")
OUT_MD = os.path.join(ROOT, "results", "gswfred_vs_fb_changes_corr_1980-2009.md")
OUT_CSV = os.path.join(ROOT, "results", "gswfred_vs_fb_changes_corr_1980-2009.csv")


def pearson(x, y):
    return float(np.corrcoef(x, y)[0, 1])


def main():
    new = pd.read_csv(NEW_FILE)
    fb = pd.read_csv(FB_FILE)
    new["ym"] = new["date"] // 100
    fb["ym"] = fb["date"] // 100

    new = new[new["ym"].between(198001, 200912)].set_index("ym").sort_index()
    fb = fb[fb["ym"].between(198001, 200912)].set_index("ym").sort_index()

    records = []
    for m in MCOLS:
        da = new[m].diff()
        db = fb[m].diff()
        joint = pd.concat([db, da], axis=1).dropna()
        d_fb, d_new = joint.iloc[:, 0].to_numpy(), joint.iloc[:, 1].to_numpy()
        if len(d_fb) < 2:
            records.append(
                {"maturity": int(m), "n": 0, "corr": np.nan,
                 "sd_fb_chg": np.nan, "sd_new_chg": np.nan}
            )
            continue
        records.append(
            {
                "maturity": int(m),
                "n": int(len(d_fb)),
                "corr": pearson(d_fb, d_new),
                "sd_fb_chg": float(d_fb.std(ddof=1)),
                "sd_new_chg": float(d_new.std(ddof=1)),
            }
        )

    stats = pd.DataFrame(records)
    stats.to_csv(OUT_CSV, index=False, float_format="%.6f")
    print("wrote", OUT_CSV)

    lines = [
        "# Correlation of monthly yield changes: GSW+FRED vs JKV2014 Fama-Bliss",
        "",
        "Window: 1980:01-2009:12. Change = month-over-month difference "
        "(t - (t-1)) of each month-end yield. Pearson correlation computed on "
        "months where both panels have consecutive observations. DGS3MO/"
        "DGS6MO begin 1981-09-01, so 3M/6M/9M use 1981:10-2009:12 "
        "(n = 339); 12M+ maturities use 1980:02-2009:12 (n = 359).",
        "",
        "| Mat (mo) | n | corr(chg) | sd FB chg | sd new chg |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for _, r in stats.iterrows():
        lines.append(
            f"| {int(r['maturity']):>3} | {int(r['n']):>4} | "
            f"{r['corr']:8.4f} | {100*r['sd_fb_chg']:7.2f} | "
            f"{100*r['sd_new_chg']:7.2f} |"
        )
    lines.append("")
    text = "\n".join(lines)
    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("wrote", OUT_MD)

    print(stats.to_string(index=False, formatters={
        "corr": lambda v: f"{v:.4f}",
    }))


if __name__ == "__main__":
    main()
