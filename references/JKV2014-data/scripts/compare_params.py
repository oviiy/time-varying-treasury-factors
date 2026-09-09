import os
import numpy as np

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from jkv_lib import build_system, MATURITIES, load_yields, kalman_filter

res = os.path.join("..", "results")

# Paper Table II (SDFM LR) and DFM values, 3 decimals
dfm_paper = np.array(
    [
        [1.000, 1.000, 0.000],
        [1.009, 0.973, 0.253],
        [1.013, 0.917, 0.439],
        [1.005, 0.850, 0.645],
        [1.006, 0.764, 0.829],
        [1.012, 0.700, 0.890],
        [1.017, 0.645, 0.918],
        [1.008, 0.595, 0.946],
        [1.000, 0.500, 1.000],
        [1.002, 0.424, 0.957],
        [1.004, 0.301, 0.852],
        [0.997, 0.212, 0.729],
        [1.003, 0.138, 0.636],
        [0.997, 0.091, 0.470],
        [1.002, 0.039, 0.316],
        [1.007, 0.014, 0.192],
        [1.000, 0.000, 0.000],
    ]
)

sdfm_paper = np.array(
    [
        [1.000, 1.000, 0.000],
        [1.013, 0.956, 0.213],
        [1.016, 0.905, 0.423],
        [1.007, 0.841, 0.628],
        [1.007, 0.763, 0.807],
        [1.015, 0.691, 0.889],
        [1.017, 0.643, 0.912],
        [1.009, 0.592, 0.942],
        [1.000, 0.500, 1.000],
        [1.001, 0.426, 0.965],
        [1.000, 0.304, 0.856],
        [0.997, 0.215, 0.742],
        [0.995, 0.146, 0.649],
        [0.995, 0.088, 0.490],
        [0.996, 0.045, 0.335],
        [0.998, 0.018, 0.226],
        [1.000, 0.000, 0.000],
    ]
)

for model, paper in [("dfm", dfm_paper), ("sdfm", sdfm_paper)]:
    th = np.load(os.path.join(res, f"fullsample_{model}.npy"))
    sys = build_system(th, model)
    Lam = sys["Lambda"]
    print(f"\n=== {model.upper()} loadings vs paper (max abs diff "
          f"{np.max(np.abs(Lam - paper)):.4f}) ===")
    print("mat | " + " | ".join(f"paper{ j+1}" for j in range(3))
          + " | " + " | ".join(f"ours{j+1}" for j in range(3)))
    for i, m in enumerate(MATURITIES.astype(int)):
        print(f"{m:4d}| " + " | ".join(f"{paper[i, j]:.3f}" for j in range(3))
              + " | " + " | ".join(f"{Lam[i, j]:.3f}" for j in range(3)))

    print("Phi ours:")
    print(np.round(sys["Phi"], 3))
    print("Q ours:")
    print(np.round(sys["Q"], 3))
    print("eig Phi:", np.round(np.linalg.eigvals(sys["Phi"]), 4))

for model in ["dns", "fsn"]:
    th = np.load(os.path.join(res, f"fullsample_{model}.npy"))
    sys = build_system(th, model)
    print(f"\n=== {model.upper()} ===")
    if model == "dns":
        print("theta (lambda):", th[-1])
    print("Phi:", np.round(sys["Phi"], 3))
    print("Q:", np.round(sys["Q"], 3))
