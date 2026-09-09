import os
import numpy as np
import pandas as pd

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

tb = pd.read_csv(os.path.join(root, "tb3ms.csv"), parse_dates=["observation_date"])
tb = tb[(tb["observation_date"] >= "2009-06-01") & (tb["observation_date"] <= "2012-06-01")]
tb["ym"] = tb["observation_date"].dt.year * 100 + tb["observation_date"].dt.month
tb3 = tb.groupby("ym")["TB3MS"].mean()

dgs = pd.read_csv(os.path.join(root, "dgs3mo.csv"), parse_dates=["observation_date"])
dgs = dgs[(dgs["observation_date"] >= "2009-06-01") & (dgs["observation_date"] <= "2012-06-01")]
dgs = dgs.set_index("observation_date")["DGS3MO"]

dgs6 = pd.read_csv(os.path.join(root, "dgs6mo.csv"), parse_dates=["observation_date"])
dgs6 = dgs6[(dgs6["observation_date"] >= "2009-06-01") & (dgs6["observation_date"] <= "2012-06-01")]
dgs6 = dgs6.set_index("observation_date")["DGS6MO"]

ext = pd.read_csv(os.path.join(root, "UnsmFB_GSW_70-2608.csv"))
ext["ym"] = ext["date"] // 100
ours = ext[ext["ym"].between(200906, 201206)].set_index("ym")["3"]

print("month | our 3m | DGS3MO | our 6m | DGS6MO | TB3MS avg")
for ym, v in ours.items():
    ymd = ext.set_index("ym").loc[ym, "date"]
    dt = pd.Timestamp(str(ymd))
    d = dgs.reindex([dt])
    dval = d.iloc[0] if dt in dgs.index else np.nan
    v6 = ext.set_index("ym").loc[ym, "6"]
    d6 = dgs6.reindex([dt])
    d6val = d6.iloc[0] if dt in dgs6.index else np.nan
    m = tb3.get(ym, np.nan)
    print(f"{ym} | {v:7.3f} | {dval:7.2f} | {v6:7.3f} | {d6val:7.2f} | {m:8.3f}")
