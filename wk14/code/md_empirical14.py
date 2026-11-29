"""Markdown tables of the wk14 empirical grid."""
from pathlib import Path
import pandas as pd
R = Path(__file__).resolve().parents[1] / "results"
d = pd.read_json(R / "empirical14_rows.jsonl", lines=True)
d.to_csv(R / "empirical14.csv", index=False, float_format="%.4f")
ORDER = ["JKV17 1970-1989", "JKV17 1980-1999", "JKV17 1985-2007", "JKV17 1990-2009", "JKV17 1970-2009",
         "GSW17 1990-2009", "GSW17 1982-2007", "GSW17 2010-2026",
         "Tsy8 1990-2007", "Tsy8 1990-2009", "Tsy8 1990-2026", "Tsy8 2010-2026",
         "CMT8 1982-1999", "CMT8 1982-2007", "CMT8 1990-2009"]
e = d[(d.hmult == 2) & (d.method == "bt_wp")]
loo = d[(d.method == "bt_wp+loo")]


def p(x):
    return "<0.002" if x <= 0.0021 else f"{x:.3f}"


out = ["**表 E：实证 bootstrap p 值（最终方法，B=499；标准化数据；括号里是 AR 阶数）**", "",
       "| 样本 | T | r | AIC, pmax 6 | AIC, pmax 12 | BIC, pmax 12 | N(0,1)（AIC 6） | 未中心化水平数据（wk13 做法），AIC 6 |", "|---|---|---|---|---|---|---|---|"]
for s in ORDER:
    for r in (3, 4):
        g = e[(e["sample"] == s) & (e["rank"] == r)]
        if not len(g):
            continue
        c = lambda form, lag: g[(g.form == form) & (g.lag == lag)].iloc[0]
        a6, a12, b12, raw = c("std", "aic6"), c("std", "aic12"), c("std", "bic12"), c("raw", "aic6")
        out.append(f"| {s} | {a6['T']} | {r} | {p(a6.p_boot)}（{a6.ar_order}） | {p(a12.p_boot)}（{a12.ar_order}） | "
                   f"{p(b12.p_boot)}（{b12.ar_order}） | {p(a6.p_asy)} | {p(raw.p_boot)} |")
b = d[(d.form == "std") & (d.lag == "aic6") & (d.method == "bt_wp")]
core = sorted(set(b[b.hmult != 2]["sample"]), key=ORDER.index)
out += ["", "**表 F：带宽敏感性（标准化、AIC pmax 6）**", "", "| 样本 | r | h×1 | h×2（主设定） | h×3 |", "|---|---|---|---|---|"]
for s in core:
    for r in (3, 4):
        g = b[(b["sample"] == s) & (b["rank"] == r)].set_index("hmult").p_boot
        out.append(f"| {s} | {r} | {p(g[1.])} | {p(g[2.])} | {p(g[3.])} |")
out += ["", "**表 G：N=8 面板的留一法因子版本（标准化；B=499）**", "",
        "| 样本 | r | 最终方法 AIC 6 | 留一法 AIC 6 | 留一法 AIC 12 | 留一法 BIC 12 |", "|---|---|---|---|---|---|"]
for s in [x for x in ORDER if x in set(loo["sample"])]:
    for r in (3, 4):
        g = loo[(loo["sample"] == s) & (loo["rank"] == r)].set_index("lag").p_boot
        m = e[(e["sample"] == s) & (e["rank"] == r) & (e.form == "std") & (e.lag == "aic6")].p_boot.iloc[0]
        out.append(f"| {s} | {r} | {p(m)} | {p(g['aic6'])} | {p(g['aic12'])} | {p(g['bic12'])} |")
(R / "empirical14.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
