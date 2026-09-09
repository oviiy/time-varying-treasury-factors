import numpy as np
from scipy.interpolate import CubicSpline

maturities = [3, 6, 9, 12, 15, 18, 21, 24, 30, 36, 48, 60, 72, 84, 96, 108, 120]
row = {m: i for i, m in enumerate(maturities, start=1)}

# knot row indices and coefficient values (Table II, SDFM LR)
factors = {
    1: {
        "knots": [3, 9, 12, 21, 30, 36, 60, 120],
        "values": [1.000, 1.016, 1.007, 1.017, 1.000, 1.001, 0.997, 1.000],
        "interp": {6: 1.013, 15: 1.007, 18: 1.015, 24: 1.009,
                   48: 1.000, 72: 0.995, 84: 0.995, 96: 0.996, 108: 0.998},
    },
    2: {
        "knots": [3, 12, 18, 21, 24, 30, 36, 48, 60, 96, 120],
        "values": [1.000, 0.841, 0.691, 0.643, 0.592, 0.500, 0.426, 0.304, 0.215, 0.045, 0.000],
        "interp": {6: 0.956, 9: 0.905, 15: 0.763, 72: 0.146, 84: 0.088, 108: 0.018},
    },
    3: {
        "knots": [3, 12, 15, 24, 30, 60, 72, 96, 108, 120],
        "values": [0.000, 0.628, 0.807, 0.942, 1.000, 0.742, 0.649, 0.335, 0.226, 0.000],
        "interp": {6: 0.213, 9: 0.423, 18: 0.889, 21: 0.912,
                   36: 0.965, 48: 0.856, 84: 0.490},
    },
}


def grid(scale):
    if scale == "idx":
        return {m: float(row[m]) for m in maturities}
    if scale == "months":
        return {m: float(m) for m in maturities}
    if scale == "logmonths":
        return {m: np.log(m) for m in maturities}
    raise ValueError


for scale in ["idx", "months", "logmonths"]:
    g = grid(scale)
    print(f"===== scale={scale} =====")
    for j, d in factors.items():
        xs = np.array([g[m] for m in d["knots"]])
        ys = np.array(d["values"])
        cs = CubicSpline(xs, ys, bc_type="natural")
        errs = []
        for m, y_hat in d["interp"].items():
            errs.append(abs(cs(g[m]) - y_hat))
        print(
            f"factor {j}: max_abs_err {max(errs):.4f} rmse "
            f"{np.sqrt(np.mean(np.square(errs))):.4f}"
        )
