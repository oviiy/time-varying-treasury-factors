"""Why does raw power fall in the JKV 'loading shift + vol x1.5' cell?  For each replication store the
observed J and the 95% quantile of its own bootstrap distribution (B=99, no early stopping), for PC factors
and BT factors, under the alternative and under matching nulls."""
import os
for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"): os.environ[v] = "1"
import sys, json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "claude_lib")]
import dgp, bt14
SC = sys.argv[1].split(",")
METH = [tuple(m.split("/")) for m in sys.argv[2].split(",")]
MODELS = dgp.read_models()


def one(a):
    sc, rep, ds = a
    model = MODELS[ds]
    seed = 7_000_000 + 10_000 * list(dgp.SCENARIOS).index(sc) + rep
    y, _ = dgp.simulate(model, sc, 240, seed)
    x = (y - y.mean(0)) / y.std(0, ddof=1)
    out = []
    for fac, res in METH:
        r = bt14.test(x, 3 + ("_r4_" in sc), int(os.environ.get("DIAG_B", 99)), seed + 13, factors=fac, prep=res.split("_")[0], addback="add" in res, reselect="rs" in res, mult="normal" if "nrm" in res else "rademacher", bc="bc" in res,
                      early=False, return_draws=True)
        out.append(dict(dataset=ds, scenario=sc, rep=rep, method=f"{fac}/{res}", J=r["stat"], q95=float(np.quantile(r["boot"], .95)),
                        bmean=float(r["boot"].mean()), bsd=float(r["boot"].std()), p=r["p_lb"]))
    return out


if __name__ == "__main__":
    rows = []
    with ProcessPoolExecutor(4) as ex:
        for o in ex.map(one, [(s, r, ds) for s in SC for r in range(int(sys.argv[4])) for ds in sys.argv[5].split(",")]):
            rows += o
    d = pd.DataFrame(rows)
    d.to_csv(HERE.parent / "results" / f"diag_quantiles_{sys.argv[3]}.csv", index=False)
    g = d.groupby(["dataset", "scenario", "method"])
    print(g[["J", "q95", "bmean", "bsd"]].median().round(2).to_string())
    print((g.p.apply(lambda s: (s < .05).mean() * 100)).round(1).to_string())
