"""Checks of the rebuild against the numbers printed in David (1989), footnotes 17 and 18, and planted errors.

Usage: python3 test/test_all.py <inputs folder> [<out folder>]
Writes checks.txt to the out folder. Exit code 1 if any check fails.
Printed targets live here only, never in code/.
"""
import csv
import hashlib
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "code"))
import numpy as np  # noqa: E402
from read_companion import footnote18, open_pdf, table5  # noqa: E402
from run_all import main, ols, predict  # noqa: E402

# Printed in the companion, footnote 17 (PDF p. 28) and footnote 18 (PDF p. 29): (value, decimals printed)
TARGETS = {
    "intercept": (0.226, 3), "se_intercept": (0.973, 3),
    "slope": (1.21, 2),  # third decimal not legible in the scan
    "se_slope": (0.508, 3), "r2_adj": (0.251, 3), "F_1_13": (5.68, 2),
    "predicted_accel": (2.42, 2),
}

lines, failed = [], 0


def check(name, ours, printed, ok):
    global failed
    failed += 0 if ok else 1
    lines.append(f"{'PASSED' if ok else 'FAILED'}\t{name}\tours {ours}\tprinted {printed}")


def rounds_to(v, target, dec):
    return round(v + 0.0, dec) == round(target, dec) or abs(v - target) <= 0.5 * 10 ** (-dec) + 1e-12


def main_checks(inputs, outdir):
    fit, pred, share = main(inputs, outdir)
    got = {"intercept": fit["a"], "se_intercept": fit["se_a"], "slope": fit["b"], "se_slope": fit["se_b"],
           "r2_adj": fit["r2adj"], "F_1_13": fit["F"], "predicted_accel": pred}
    for k, (t, d) in TARGETS.items():
        band = abs(got[k] / t - 1) <= 0.04
        check(f"{k}: rounds to printed digits (within 4 percent: {band})", f"{got[k]:.4f}", t, rounds_to(got[k], t, d))
    check("share 2.42/5.12: rounds to 0.47 and is below one half", f"{share:.4f}", "0.47, 'rather less than one-half'",
          round(share, 2) == 0.47 and share < 0.5)
    check("n of industries", fit["n"], 15, fit["n"] == 15)
    return fit, pred


# Added at the second check (28 Dec 2026): the checks above all fail on a miss, so they cannot catch an error of ours.
# These guard our own chain. PARSED_SHA256 is the hash of the parsed Table 5 (rows sorted by name, two decimals,
# tab separated); it was set once after the parse was compared cell by cell with two copies typed by eye from the scan.
PARSED_SHA256 = "57772898b881995f9b6595f4a5ad4e9187964519e021ce2e3998b1f27642b8b9"


def canonical(rows):
    rs = sorted(rows, key=lambda r: r["industry"])
    return "\n".join(f"{r['industry']}\t{r['col1']:.2f}\t{r['col2']:.2f}\t{r['col3']:.2f}\t{r['col4']:.2f}" for r in rs)


def independent_fit(rows):
    """Slope, intercept and prediction by the textbook formulas, apart from run_all.ols."""
    y = np.array([q["col2"] for q in rows]); x = np.array([q["col3"] for q in rows])
    sxx = ((x - x.mean()) ** 2).sum(); b = ((x - x.mean()) * (y - y.mean())).sum() / sxx; a = y.mean() - b * x.mean()
    s2 = ((y - a - b * x) ** 2).sum() / (len(y) - 2)
    return a, b, np.sqrt(s2 / sxx), a + b * 1.81


def own_chain_checks(inputs, fit, pred):
    rows = table5(open_pdf(os.path.join(inputs, "twerp339.pdf")))
    a, b, se_b, p = independent_fit(rows)
    ok = max(abs(a - fit["a"]), abs(b - fit["b"]), abs(se_b - fit["se_b"]), abs(p - pred)) < 1e-9
    check("our fit equals a fit by textbook formulas on the parsed Table 5 (a, b, se of b, prediction)",
          f"{fit['b']:.6f} vs {b:.6f}; {pred:.6f} vs {p:.6f}", "equal", ok)
    return p, b


def parse_checks(inputs, outdir):
    doc = open_pdf(os.path.join(inputs, "twerp339.pdf"))
    rows = {r["industry"]: r for r in table5(doc)}
    got = hashlib.sha256(canonical(rows.values()).encode()).hexdigest()
    check("Table 5 parse equals the parse checked by eye (sha256 of the parsed table)", got[:12], PARSED_SHA256[:12],
          got == PARSED_SHA256)
    typed_path = os.path.join(HERE, "table5_typed.tsv")  # a typed copy, kept outside the public repository
    if os.path.exists(typed_path):
        with open(typed_path) as f:
            typed = list(csv.DictReader(f, delimiter="\t"))
        bad = [t["industry"] for t in typed
               if any(abs(rows[t["industry"]][c] - float(t[c])) > 1e-9 for c in ("col1", "col2", "col3", "col4"))]
        check("Table 5 parse equals the copy typed by eye from the scan (60 cells)", f"{60 - 4 * len(bad)} of 60 rows' cells", 60, not bad)
    x, acc = footnote18(doc)
    check("footnote 18 inputs parsed", f"{x}, {acc}", "1.81, 5.12", (x, acc) == (1.81, 5.12))
    with open(os.path.join(outdir, "rule_checks.tsv")) as f:
        for r in csv.DictReader(f, delimiter="\t"):
            check(f"rule under Table 5: col. 2 = 0.71 x col. 1, {r['row']}", r["0.71 x col1, rounded"],
                  r["col2 as printed"], r["passed"] == "True")
    return rows


def planted(rows, base_pred, base_b):
    """Each planted error must move the prediction or the slope away from our own result.
    (Before the second check they were compared with the printed 2.42 and 1.21; on a miss that test could not fail.)"""
    r = list(rows.values())
    y = np.array([q["col2"] for q in r]); x = np.array([q["col3"] for q in r])

    def broken(fit, pred):
        return abs(pred - base_pred) > 0.005 or abs(fit["b"] - base_b) > 0.005

    f = ols(y, x, intercept=False); check("T1 no intercept: must fail", f"pred {predict(f, 1.81):.3f}, b {f['b']:.3f}", "fails", broken(f, predict(f, 1.81)))
    y1 = np.array([q["col1"] for q in r]); f = ols(y1, x)
    check("T2 Kendrick col. 1 as ACCEL: must fail", f"pred {predict(f, 1.81):.3f}, b {f['b']:.3f}", "fails", broken(f, predict(f, 1.81)))
    g = ols(x, y)  # x = c + d y  ->  y = (x - c)/d
    pred3 = (1.81 - g["a"]) / g["b"]; f3 = {"b": 1 / g["b"]}
    check("T3 reverse regression, inverted: must fail", f"pred {pred3:.3f}, b {f3['b']:.3f}", "fails", broken(f3, pred3))
    keep = x < x.max(); f = ols(y[keep], x[keep])
    check("T4 paper products dropped: must fail", f"pred {predict(f, 1.81):.3f}, b {f['b']:.3f}", "fails", broken(f, predict(f, 1.81)))
    x4 = np.array([q["col4"] for q in r]); f = ols(y, x4)
    check("T5 col. 4 in place of col. 3: must fail", f"pred {predict(f, 1.81):.3f}, b {f['b']:.3f}", "fails", broken(f, predict(f, 1.81)))
    # T6: a missing input stops with a clear message
    with tempfile.TemporaryDirectory() as empty:
        p = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "code", "run_all.py"), empty, empty],
                           capture_output=True, text=True)
        check("T6 missing input stops with a message", (p.returncode, p.stderr.strip()[:5]), "nonzero, STOP",
              p.returncode != 0 and "STOP: input missing" in p.stderr)
    # T7: a corrupted copy of the PDF is refused by its checksum
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "twerp339.pdf"), "wb").write(b"%PDF-1.4 not the paper")
        p = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "code", "run_all.py"), d, d],
                           capture_output=True, text=True)
        check("T7 wrong file refused by checksum", (p.returncode, p.stderr.strip()[:5]), "nonzero, STOP",
              p.returncode != 0 and "not the expected file" in p.stderr)


def diagnostics(rows, outdir):
    """Marked diagnostics of a miss; they carry no level and change nothing.
    An OLS line with an intercept passes through the means of the data it was fitted on. Evaluate the printed line
    at the mean of the printed col. 3 and compare with the mean of the printed col. 2."""
    r = list(rows.values())
    my, mx = np.mean([q["col2"] for q in r]), np.mean([q["col3"] for q in r])
    a, b = TARGETS["intercept"][0], TARGETS["slope"][0]
    d = [f"DIAGNOSTIC\tmean of col. 2 (ACCEL) over the 15 printed rows\t{my:.4f}",
         f"DIAGNOSTIC\tmean of col. 3 (CHSEMHP) over the 15 printed rows\t{mx:.4f}",
         f"DIAGNOSTIC\tprinted line 0.226 + 1.21 x mean of col. 3\t{a + b * mx:.4f}",
         f"DIAGNOSTIC\tmean of col. 3 at which the printed line gives the mean of col. 2\t{(my - a) / b:.4f}",
         f"DIAGNOSTIC\tprinted F from printed slope and SE, (1.21/0.508)^2\t{(1.21 / 0.508) ** 2:.3f}",
         f"DIAGNOSTIC\tprinted R2(adj.) implied by printed F(1,13)=5.68\t{1 - (1 - 5.68 / 18.68) * 14 / 13:.4f}"]
    # Added at the second check: rows of Table 5 run from high to low col. 2 within each printed block; list any row
    # out of that order (the PDF order of rows is kept by the parse).
    order = [q["col2"] for q in r]
    out_of_order = [r[i]["industry"] for i in range(1, len(r) - 1)
                    if order[i] < order[i + 1] and order[i - 1] >= order[i + 1]]
    d.append(f"DIAGNOSTIC\trows out of the high-to-low order of col. 2\t{', '.join(out_of_order) or 'none'}")
    with open(os.path.join(outdir, "diagnostics.txt"), "w") as f:
        f.write("\n".join(d) + "\n")
    print("\n".join(d))


if __name__ == "__main__":
    inputs = sys.argv[1]
    outdir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "out")
    fit, pred = main_checks(inputs, outdir)
    base_pred, base_b = own_chain_checks(inputs, fit, pred)
    rows = parse_checks(inputs, outdir)
    planted(rows, base_pred, base_b)
    diagnostics(rows, outdir)
    with open(os.path.join(outdir, "checks.txt"), "w") as f:
        f.write("\n".join(lines) + f"\n{len(lines) - failed} passed, {failed} failed\n")
    print("\n".join(lines)); print(f"{len(lines) - failed} passed, {failed} failed")
    sys.exit(1 if failed else 0)
