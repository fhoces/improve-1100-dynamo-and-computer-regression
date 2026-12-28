"""Rebuild the electrification result behind David (1990), from the inputs printed in David (1989).

Usage: python3 code/run_all.py <inputs folder> [<out folder>]
The inputs folder must hold twerp339.pdf (see inputs/SOURCES.tsv for its public address).
Writes results.tsv, rule_checks.tsv and choices.tsv to the out folder (test/test_all.py writes checks.txt) (default: out/ beside code/).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from read_companion import footnote18, open_pdf, table5  # noqa: E402


def ols(y, x, intercept=True):
    """Classical OLS of y on x. Returns dict with a, b, se_a, se_b, r2, r2adj, F, sigma2, XtX_inv."""
    y = np.asarray(y, float)
    x = np.asarray(x, float)
    n = len(y)
    X = np.column_stack([np.ones(n), x]) if intercept else x[:, None]
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ X.T @ y
    resid = y - X @ beta
    k = X.shape[1]
    sigma2 = resid @ resid / (n - k)
    se = np.sqrt(np.diag(XtX_inv) * sigma2)
    tss = ((y - y.mean()) ** 2).sum() if intercept else (y ** 2).sum()
    r2 = 1 - (resid @ resid) / tss
    r2adj = 1 - (1 - r2) * (n - 1) / (n - k) if intercept else float("nan")
    out = {"n": n, "sigma2": sigma2, "XtX_inv": XtX_inv, "r2": r2, "r2adj": r2adj}
    if intercept:
        out.update(a=beta[0], b=beta[1], se_a=se[0], se_b=se[1], F=(beta[1] / se[1]) ** 2)
    else:
        out.update(a=0.0, b=beta[0], se_a=float("nan"), se_b=se[0], F=(beta[0] / se[0]) ** 2)
    return out


def predict(fit, x0):
    return fit["a"] + fit["b"] * x0


def main(inputs, outdir):
    pdf = os.path.join(inputs, "twerp339.pdf")
    if not os.path.exists(pdf):
        sys.exit(f"STOP: input missing: {pdf} (public address in inputs/SOURCES.tsv)")
    doc = open_pdf(pdf)
    rows = table5(doc)
    x_agg, accel_agg = footnote18(doc)

    accel = [r["col2"] for r in rows]
    chsemhp = [r["col3"] for r in rows]
    fit = ols(accel, chsemhp)
    pred = predict(fit, x_agg)
    share = pred / accel_agg

    # Diagnostics (do not carry the level): slope set to zero, and the 95 percent interval of the prediction.
    x0 = np.array([1.0, x_agg])
    se_pred = float(np.sqrt(x0 @ fit["XtX_inv"] @ x0 * fit["sigma2"]))
    t975_13 = 2.160368656  # Student t, 13 degrees of freedom, 0.975 quantile (standard table value)
    mean_accel = float(np.mean(accel))
    mean_x = float(np.mean(chsemhp))

    os.makedirs(outdir, exist_ok=True)
    res = [
        ("n_industries", fit["n"]),
        ("intercept", fit["a"]), ("se_intercept", fit["se_a"]),
        ("slope", fit["b"]), ("se_slope", fit["se_b"]),
        ("r2", fit["r2"]), ("r2_adj", fit["r2adj"]), ("F_1_13", fit["F"]),
        ("chsemhp_all_manufacturing", x_agg), ("tfp_acceleration_table2", accel_agg),
        ("predicted_accel", pred), ("share_of_acceleration", share),
        ("diag_mean_accel_slope_zero", mean_accel), ("diag_mean_chsemhp", mean_x),
        ("diag_se_prediction", se_pred),
        ("diag_pred_95_low", pred - t975_13 * se_pred), ("diag_pred_95_high", pred + t975_13 * se_pred),
        ("diag_share_95_low", (pred - t975_13 * se_pred) / accel_agg),
        ("diag_share_95_high", (pred + t975_13 * se_pred) / accel_agg),
    ]
    with open(os.path.join(outdir, "results.tsv"), "w") as f:
        f.write("quantity\tvalue\n")
        for k, v in res:
            f.write(f"{k}\t{v:.6f}\n" if isinstance(v, float) else f"{k}\t{v}\n")

    # Machinery rows of col. 2 = 0.71 x col. 1 (rule stated under Table 5).
    mach = {r["industry"]: r for r in rows if r["industry"].startswith("Machinery")}
    rule_checks = [(name, round(0.71 * r["col1"], 2), r["col2"]) for name, r in sorted(mach.items())]
    with open(os.path.join(outdir, "rule_checks.tsv"), "w") as f:
        f.write("row\t0.71 x col1, rounded\tcol2 as printed\tpassed\n")
        for name, built, printed in rule_checks:
            f.write(f"{name}\t{built:.2f}\t{printed:.2f}\t{abs(built - printed) < 0.005}\n")
    import shutil
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "choices.tsv"), os.path.join(outdir, "choices.tsv"))
    print(f"n={fit['n']} a={fit['a']:.4f} ({fit['se_a']:.4f}) b={fit['b']:.4f} ({fit['se_b']:.4f}) "
          f"R2adj={fit['r2adj']:.4f} F={fit['F']:.3f} pred@{x_agg}={pred:.4f} share={share:.4f}")
    return fit, pred, share


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "out")
    main(sys.argv[1], out)
