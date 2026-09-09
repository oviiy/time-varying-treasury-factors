"""Compare the GSW+FRED month-end panel with the JKV2014 CRSP Fama-Bliss
zero-yield data over 1980:01-2009:12, maturity by maturity."""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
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
OUT_MD = os.path.join(ROOT, "results", "gswfred_vs_fb_1980-2009.md")
OUT_CSV = os.path.join(ROOT, "results", "gswfred_vs_fb_1980-2009.csv")
OUT_DIFF_CSV = os.path.join(ROOT, "results", "gswfred_minus_fb_monthly_1980-2009.csv")
OUT_PNG = os.path.join(ROOT, "results", "gswfred_vs_fb_1980-2009.png")


def per_maturity_stats(sub, maturities):
    recs = []
    for m in maturities:
        a = sub[f"{m}_fb"]
        b = sub[f"{m}_new"]
        d = (b - a).dropna()
        mask = d.index
        if len(d) == 0:
            recs.append(
                {
                    "maturity": int(m), "n": 0, "fb_mean": np.nan,
                    "new_mean": np.nan, "diff_mean": np.nan, "diff_sd": np.nan,
                    "mae": np.nan, "rmse": np.nan, "maxabs": np.nan,
                    "corr": np.nan,
                }
            )
            continue
        aa, bb = a.loc[mask], b.loc[mask]
        recs.append(
            {
                "maturity": int(m),
                "n": len(d),
                "fb_mean": float(aa.mean()),
                "new_mean": float(bb.mean()),
                "diff_mean": float(d.mean()),
                "diff_sd": float(d.std(ddof=1)),
                "mae": float(d.abs().mean()),
                "rmse": float(np.sqrt((d**2).mean())),
                "maxabs": float(d.abs().max()),
                "corr": float(np.corrcoef(aa, bb)[0, 1]) if len(d) > 1 else np.nan,
            }
        )
    return pd.DataFrame(recs)


def pooled_stats(sub, maturities):
    parts = []
    for m in maturities:
        d = (sub[f"{m}_new"] - sub[f"{m}_fb"]).dropna()
        if len(d) == 0:
            continue
        parts.append(
            pd.DataFrame(
                {
                    "fb": sub.loc[d.index, f"{m}_fb"].to_numpy(),
                    "new": sub.loc[d.index, f"{m}_new"].to_numpy(),
                    "diff": d.to_numpy(),
                }
            )
        )
    if not parts:
        return {}
    p = pd.concat(parts, ignore_index=True)
    return {
        "n": len(p),
        "fb_mean": float(p["fb"].mean()),
        "new_mean": float(p["new"].mean()),
        "diff_mean": float(p["diff"].mean()),
        "diff_sd": float(p["diff"].std(ddof=1)),
        "mae": float(p["diff"].abs().mean()),
        "rmse": float(np.sqrt((p["diff"] ** 2).mean())),
        "maxabs": float(p["diff"].abs().max()),
        "corr": float(np.corrcoef(p["fb"], p["new"])[0, 1]),
    }


def fmt_row(rec):
    return (
        f"| {int(rec['maturity']):>3} | {int(rec['n']):>4} | "
        f"{rec['fb_mean']:7.3f} | {rec['new_mean']:7.3f} | "
        f"{100*rec['diff_mean']:+7.2f} | {100*rec['diff_sd']:6.2f} | "
        f"{100*rec['mae']:6.2f} | {100*rec['rmse']:6.2f} | "
        f"{100*rec['maxabs']:6.2f} | {rec['corr']:6.4f} |"
    )


def main():
    new = pd.read_csv(NEW_FILE)
    fb = pd.read_csv(FB_FILE)
    new["ym"] = new["date"] // 100
    fb["ym"] = fb["date"] // 100

    fb = fb[fb["ym"].between(198001, 200912)]
    new = new[new["ym"].between(198001, 200912)]

    # date-alignment check within the comparison window
    fb_dates = fb.set_index("ym")["date"]
    new_dates = new.set_index("ym")["date"]
    common = fb_dates.index.intersection(new_dates.index)
    mismatch = common[fb_dates.loc[common].to_numpy() != new_dates.loc[common].to_numpy()]
    print(
        f"comparison months: {len(common)}; rows where FB and GSW-FRED dates "
        f"differ: {len(mismatch)}"
    )
    if len(mismatch):
        for ym in mismatch:
            print(
                f"  {ym}: FB {fb_dates.loc[ym]} vs GSW-FRED {new_dates.loc[ym]}"
            )
        mismatch_lines = "; ".join(
            f"{ym}: FB {fb_dates.loc[ym]}, GSW-FRED {new_dates.loc[ym]}"
            for ym in mismatch
        )
    else:
        mismatch_lines = ""

    df = pd.merge(
        fb[["ym"] + MCOLS].rename(columns={c: f"{c}_fb" for c in MCOLS}),
        new[["ym", "date"] + MCOLS].rename(columns={c: f"{c}_new" for c in MCOLS}),
        on="ym",
        how="inner",
    ).sort_values("ym").reset_index(drop=True)
    df["date"] = df["date"].astype(int)
    print("merged rows:", len(df), "; months", df["ym"].iloc[0], "->",
          df["ym"].iloc[-1])

    stats = per_maturity_stats(df, MCOLS)

    # pooled statistics for readability
    groups = {
        "3M-9M (<1y)": [3, 6, 9],
        "12M-24M (1-2y)": [12, 15, 18, 21, 24],
        "30M-60M (2.5-5y)": [30, 36, 48, 60],
        "72M-120M (6-10y)": [72, 84, 96, 108, 120],
        "all 3M-120M": MCOLS,
    }

    lines = []
    lines.append("# GSW+FRED month-end panel vs JKV2014 CRSP Fama-Bliss data")
    lines.append("")
    lines.append(
        "Comparison window: 1980:01-2009:12 (monthly, end-of-month). "
        "Difference = GSW+FRED new panel minus JKV2014 Fama-Bliss, in "
        "percentage points (bp = pp x 100)."
    )
    lines.append("")
    lines.append(
        "Coverage note: DGS3MO/DGS6MO begin 1981-09-01, so rows for "
        "1980:01-1981:08 are excluded from the 3M/6M/9M statistics (n<340); "
        "12M+ maturities use the full 1980:01-2009:12 window."
    )
    lines.append("")
    if mismatch_lines:
        lines.append(
            "Date note: in 4 of 360 months the two panels are dated one "
            "business day apart and are compared on the YYYYMM grid "
            f"({mismatch_lines})."
        )
        lines.append("")
    lines.append("| Mat (mo) | n | FB mean | New mean | mean diff | sd diff | MAE | RMSE | max | corr |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for _, r in stats.iterrows():
        lines.append(fmt_row(r))
    lines.append("")
    lines.append("### Pooled statistics (all differences in bp)")
    lines.append("")
    lines.append("| Maturity group | n | mean diff | sd diff | MAE | RMSE | max | corr |")
    lines.append("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for name, ms in groups.items():
        p = pooled_stats(df, ms)
        if not p:
            continue
        lines.append(
            f"| {name} | {p['n']} | {100*p['diff_mean']:+7.2f} | "
            f"{100*p['diff_sd']:6.2f} | {100*p['mae']:6.2f} | "
            f"{100*p['rmse']:6.2f} | {100*p['maxabs']:6.2f} | "
            f"{p['corr']:6.4f} |"
        )

    md = "\n".join(lines) + "\n"
    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write(md)
    print("wrote", OUT_MD)

    stats.to_csv(OUT_CSV, index=False, float_format="%.6f")
    print("wrote", OUT_CSV)

    # monthly difference panel (wide)
    diff_panel = df[["ym", "date"]].copy()
    for m in MCOLS:
        diff_panel[f"{m}"] = df[f"{m}_new"] - df[f"{m}_fb"]
    diff_panel.to_csv(OUT_DIFF_CSV, index=False, float_format="%.6f", na_rep="")
    print("wrote", OUT_DIFF_CSV)

    # figure: levels and differences at 3M, 12M, 60M, 120M
    dates = pd.to_datetime(df["date"].astype(str))
    fig, axes = plt.subplots(
        4, 2, figsize=(13, 14), sharex=True,
        gridspec_kw={"hspace": 0.12, "wspace": 0.22},
    )
    plot_mats = [3, 12, 60, 120]
    for i, m in enumerate(plot_mats):
        c = str(m)
        ax0, ax1 = axes[i, 0], axes[i, 1]
        ax0.plot(dates, df[f"{c}_fb"], lw=1.1, color="#1f77b4",
                 label="JKV2014 Fama-Bliss")
        ax0.plot(dates, df[f"{c}_new"], lw=1.1, color="#d62728",
                 label="GSW+FRED (new)")
        ax0.set_ylabel("yield (%)" if i == 2 else "")
        ax0.set_title(f"{m}-month maturity", loc="left", fontsize=10)
        if i == 0:
            ax0.legend(loc="upper right", fontsize=8, frameon=False)

        d = (df[f"{c}_new"] - df[f"{c}_fb"]) * 100
        ax1.plot(dates, d, lw=0.8, color="#2ca02c")
        ax1.axhline(0, color="black", lw=0.7, ls="--")
        ax1.axhline(d.abs().mean(), color="gray", lw=0.7, ls=":")
        ax1.axhline(-d.abs().mean(), color="gray", lw=0.7, ls=":")
        ax1.set_ylabel("diff (bp)" if i == 2 else "")
        ax1.set_title(
            f"new - FB, MAE = {d.abs().mean():.2f} bp", loc="left", fontsize=10
        )
        if i == 0:
            ax1.legend(
                ["diff", "0", "±MAE"], fontsize=8, frameon=False, loc="lower right"
            )

    for ax in axes[:, 0]:
        ax.tick_params(labelbottom=False)
    for ax in axes[:, 1]:
        ax.tick_params(labelbottom=False)
    axes[-1, 0].tick_params(labelbottom=True)
    axes[-1, 1].tick_params(labelbottom=True)
    axes[-1, 0].set_xlabel("date")
    axes[-1, 1].set_xlabel("date")
    fig.suptitle(
        "GSW+FRED month-end yields vs JKV2014 CRSP Fama-Bliss, 1980:01-2009:12",
        fontsize=12,
    )
    fig.savefig(OUT_PNG, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUT_PNG)

    return stats


if __name__ == "__main__":
    stats = main()
