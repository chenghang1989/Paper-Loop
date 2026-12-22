#!/usr/bin/env python3
"""Run one regression probe, diagnose it, and log the attempt.

Used by /quick-test (default) and /diagnose (--diagnose). Needs numpy, pandas, scipy.

The estimator is OLS with absorbed fixed effects and one- or two-way clustered
standard errors. It is a screening tool: final tables still come from code/.
"""

import argparse
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

LOG_HEADER = (
    "# Specification Log\n\n"
    "One row per logged attempt. Never delete or edit rows; failed attempts are evidence too.\n\n"
    "| # | Time | Phase | Change | Reason | Spec | Sample | Holdout | N | Coef | SE | p | Verdict | Regressions run |\n"
    "|---|------|-------|--------|--------|------|--------|---------|---|------|----|---|---------|-----------------|\n"
)
CHANGES = ["baseline", "bug-fix", "measurement", "sample", "specification", "mechanism"]


def die(msg):
    sys.exit(f"spec_probe: {msg}")


def csv_list(text):
    return [t.strip() for t in text.split(",") if t.strip()] if text else []


def load(path):
    suffix = Path(path).suffix.lower()
    readers = {".csv": pd.read_csv, ".parquet": pd.read_parquet, ".dta": pd.read_stata,
               ".xlsx": pd.read_excel, ".pkl": pd.read_pickle}
    if suffix not in readers:
        die(f"unsupported file type {suffix}")
    return readers[suffix](path)


def add_product(df, term):
    """Create a product column for a term such as treat:post; return its parts."""
    parts = term.split(":")
    if len(parts) > 1 and term not in df:
        missing = [p for p in parts if p not in df]
        if missing:
            die(f"columns not found: {missing}")
        df[term] = df[parts].astype(float).prod(axis=1, skipna=False)
    return parts


def lower_order(term):
    """Every lower-order term of a two- or three-way product."""
    p = term.split(":")
    if len(p) == 1:
        return []
    if len(p) == 2:
        return p
    if len(p) == 3:
        return p + [f"{p[0]}:{p[1]}", f"{p[0]}:{p[2]}", f"{p[1]}:{p[2]}"]
    die("products of more than three variables are not supported")


def demean(values, codes, tol=1e-10, max_iter=10000):
    """Absorb fixed effects by alternating projections."""
    out = values - values.mean(axis=0)
    if not codes:
        return out
    counts = [np.bincount(c) for c in codes]
    scale = np.maximum(values.std(axis=0), 1e-300)
    for _ in range(max_iter):
        before = out.copy()
        for c, n in zip(codes, counts):
            for j in range(out.shape[1]):
                out[:, j] -= (np.bincount(c, weights=out[:, j], minlength=len(n)) / n)[c]
        if len(codes) == 1 or np.max(np.abs(out - before) / scale) < tol:
            return out
    die("fixed effects did not converge")


def drop_singletons(d, fe):
    start = len(d)
    while fe:
        keep = np.ones(len(d), dtype=bool)
        for f in fe:
            keep &= (d.groupby(f)[f].transform("size") > 1).to_numpy()
        if keep.all():
            break
        d = d[keep]
    return d, start - len(d)


def ols(df, y, xs, fe, cluster):
    """Return estimates for every regressor in xs; absorbed or collinear terms are listed."""
    cols = list(dict.fromkeys([y] + xs + fe + cluster))
    d = df[cols].replace([np.inf, -np.inf], np.nan).dropna()
    d, singles = drop_singletons(d, fe)
    if len(d) < len(xs) + 10:
        return {"error": f"only {len(d)} usable observations", "n": len(d)}
    raw = d[[y] + xs].to_numpy(dtype=float)
    codes = [pd.factorize(d[f])[0] for f in fe]
    w = demean(raw, codes)
    tss, yy, X = (w[:, 0] ** 2).sum(), w[:, 0], w[:, 1:]
    raw_sd = raw[:, 1:].std(axis=0)

    # Keep regressors with variation left after the fixed effects and earlier regressors.
    keep, dropped = [], []
    for j, name in enumerate(xs):
        v = X[:, j]
        if keep:
            v = v - X[:, keep] @ np.linalg.lstsq(X[:, keep], v, rcond=None)[0]
        (keep if v.std() > 1e-6 * max(raw_sd[j], 1e-300) else dropped).append(j)
    absorbed = [xs[j] for j in dropped]
    if not keep:
        return {"error": "no regressor has variation left after the fixed effects",
                "absorbed": absorbed, "n": len(d), "singletons": singles, "data": d}
    X = X[:, keep]
    bread = np.linalg.pinv(X.T @ X)
    b = bread @ X.T @ yy
    e = yy - X @ b
    n, k = X.shape

    # Fixed effects nested in a cluster do not cost degrees of freedom.
    k_fe = 0 if fe else 1
    for f in fe:
        nested = any((d.groupby(f)[c].nunique() <= 1).all() for c in cluster)
        k_fe += 0 if nested else d[f].nunique() - 1
    k_all = k + max(k_fe, 1)
    if n <= k_all:
        return {"error": "more parameters than observations", "absorbed": absorbed, "n": n}

    def meat(groups):
        score = pd.DataFrame(X * e[:, None]).groupby(groups).sum().to_numpy()
        g = len(score)
        return score.T @ score * (g / (g - 1)) * ((n - 1) / (n - k_all)), g

    if cluster:
        ids = [pd.factorize(d[c])[0] for c in cluster]
        gs = [len(np.unique(i)) for i in ids]
        if min(gs) < 2:
            return {"error": "fewer than two clusters", "absorbed": absorbed, "n": n}
        M = sum(meat(i)[0] for i in ids)
        if len(ids) == 2:
            M = M - meat(d.groupby(cluster).ngroup().to_numpy())[0]
        dof = min(gs) - 1
    else:
        gs, dof = [], n - k_all
        M = (X * e[:, None]).T @ (X * e[:, None]) * n / (n - k_all)
    var = np.diag(bread @ M @ bread)
    se = np.sqrt(np.where(var > 0, var, np.nan))
    crit = stats.t.ppf(0.975, dof)
    est = {}
    for i, j in enumerate(keep):
        t = b[i] / se[i]
        est[xs[j]] = {"b": b[i], "se": se[i], "t": t, "p": 2 * stats.t.sf(abs(t), dof),
                      "lo": b[i] - crit * se[i], "hi": b[i] + crit * se[i]}
    return {"est": est, "n": n, "clusters": gs, "absorbed": absorbed, "singletons": singles,
            "within_r2": 1 - (e @ e) / tss if tss > 0 else np.nan, "dof": dof, "data": d,
            "resid_sd_x": w[:, 1].std(), "sd_x": raw_sd[0], "sd_y": raw[:, 0].std()}


def fmt(v):
    return "n/a" if v is None or not np.isfinite(v) else f"{v:.4g}"


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    return "\n".join(out + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def verdict(r, x, sign, meaningful):
    if "error" in r or x not in r.get("est", {}):
        if x in r.get("absorbed", []):
            return "NOT_IDENTIFIED", "The fixed effects or other regressors leave no variation in X."
        return "CANNOT_RUN", r.get("error", "unknown error")
    e = r["est"][x]
    if not np.isfinite(e["p"]):
        return "CANNOT_RUN", "The clustered variance is not positive; try one-way clustering."
    if r["within_r2"] > 0.95:
        return "SUSPECT_DATA", "Within R2 above 0.95: check for a mechanical link between Y and X."
    matches = None if sign == "?" else (e["b"] > 0) == (sign == "+")
    if e["p"] < 0.05:
        if matches is False:
            return "OPPOSITE_SIGN", "Significant with the wrong sign: check coding first, then the mechanism."
        small = meaningful and max(abs(e["lo"]), abs(e["hi"])) < meaningful
        return "SIGNAL", "Significant" + (" with the expected sign." if matches else "; no expected sign was given.") + \
            (" But the whole interval is below the smallest meaningful effect." if small else "")
    if meaningful:
        if max(abs(e["lo"]), abs(e["hi"])) < meaningful:
            return "PRECISE_NULL", "The 95% interval excludes every effect as large as the smallest meaningful one."
        return "INCONCLUSIVE", "Not significant, and the interval still contains meaningful effects."
    return "INCONCLUSIVE", "Not significant. Set --meaningful to separate a true null from a weak test."


def coef_row(label, r, x):
    if "error" in r or x not in r.get("est", {}):
        return [label, "n/a", "n/a", "n/a", r.get("n", 0)]
    e = r["est"][x]
    return [label, fmt(e["b"]), fmt(e["se"]), fmt(e["p"]), r["n"]]


def diagnose(df, a, xs, base, run):
    """Sections 1-6 of the diagnosis, in the order the problems should be ruled out."""
    x, y, fe, out = a.x, a.y, a.fe, []
    used = list(dict.fromkeys([y] + xs + a.alt_x + a.alt_y))

    out.append("## 1. Data")
    if a.unit and a.time:
        out.append(f"- Duplicate {a.unit}-{a.time} rows: {int(df.duplicated([a.unit, a.time]).sum())}")
    out.append(f"- Rows in sample: {len(df)}; used in the regression: {base.get('n', 0)}; "
               f"singletons dropped: {base.get('singletons', 0)}")
    rows = []
    for v in used:
        s = pd.to_numeric(df[v], errors="coerce").replace([np.inf, -np.inf], np.nan)
        sd = s.std()
        rows.append([v, f"{s.isna().mean():.1%}", f"{(s == 0).mean():.1%}", fmt(s.mean()), fmt(sd),
                     fmt(s.min()), fmt(s.median()), fmt(s.max()),
                     fmt(((s - s.mean()).abs() / sd).max() if sd > 0 else np.nan)])
    out.append(table(["Variable", "Missing", "Zero", "Mean", "SD", "Min", "Median", "Max", "Largest abs z"], rows))
    if a.time:
        valid = df[list(dict.fromkeys([y, x, a.time]))].dropna()
        counts = valid.groupby(a.time).size()
        if len(counts):
            out.append(f"- Usable rows per {a.time}: min {counts.min()} ({counts.idxmin()}), "
                       f"max {counts.max()} ({counts.idxmax()})")

    out.append("\n## 2. Measurement")
    rows = [[main, alt, fmt(df[main].corr(df[alt])), fmt(df[main].corr(df[alt], method="spearman"))]
            for main, alts in ((x, a.alt_x), (y, a.alt_y)) for alt in alts]
    out.append(table(["Main", "Alternative", "Pearson", "Spearman"], rows) if rows
               else "- No alternative measures supplied (--alt-x, --alt-y).")

    out.append("\n## 3. Identifying variation")
    if "data" in base:
        d, rows = base["data"], []
        for i in range(len(fe) + 1):
            w = demean(d[[x]].to_numpy(dtype=float), [pd.factorize(d[f])[0] for f in fe[:i]])
            rows.append([" + ".join(fe[:i]) or "none", f"{(w.std() / d[x].std(ddof=0)) ** 2:.1%}"])
        out.append(table(["Fixed effects", "Share of X variance left"], rows))
    if a.unit:
        moves = df.dropna(subset=[x]).groupby(a.unit)[x].nunique()
        out.append(f"- Units whose X ever changes: {(moves > 1).mean():.1%} of {len(moves)}")

    out.append("\n## 4. Precision")
    if x in base.get("est", {}):
        e = base["est"][x]
        mde = (stats.t.ppf(0.975, base["dof"]) + stats.t.ppf(0.8, base["dof"])) * e["se"]
        out.append(f"- 95% interval: [{fmt(e['lo'])}, {fmt(e['hi'])}]")
        out.append(f"- Smallest effect detectable with 80% power: {fmt(mde)}")
        out.append(f"- One residual SD of X moves Y by {fmt(e['b'] * base['resid_sd_x'] / base['sd_y'])} SD")
        out.append(f"- Clusters: {base['clusters'] or 'none'}")
        if base["clusters"] and min(base["clusters"]) < 30:
            out.append("- Fewer than 30 clusters: use a wild cluster bootstrap before trusting p-values.")

    out.append("\n## 5. Specification\n")
    out.append("These rows locate a problem. They are not a menu to pick a result from.\n")
    required, rows = xs[:1 + len(a.lower)], []
    rows.append(coef_row("No fixed effects or controls", run(df, y, required, []), x))
    rows.append(coef_row("Fixed effects only", run(df, y, required, fe), x))
    for i in range(1, len(a.controls) + 1):
        rows.append(coef_row(f"+ {a.controls[i - 1]}", run(df, y, required + a.controls[:i], fe), x))
    wins = df.copy()
    for v in [y] + ([x] if df[x].nunique() > 2 and ":" not in x else []):
        wins[v] = wins[v].clip(wins[v].quantile(.01), wins[v].quantile(.99))
    rows.append(coef_row("Winsorized 1/99", run(wins, y, xs, fe), x))
    # Shifting a treat:post term is not a placebo; those designs need an event study.
    if ":" not in x and a.unit and a.time and pd.api.types.is_numeric_dtype(df[a.time]) \
            and not df.duplicated([a.unit, a.time]).any():
        for shift, label in ((1, "X lagged one period"), (2, "X lagged two periods"),
                             (-1, "X one period ahead (placebo)")):
            other = df[[a.unit, a.time, x]].copy()
            other[a.time] += shift
            moved = df.drop(columns=x).merge(other, on=[a.unit, a.time], how="left")
            rows.append(coef_row(label, run(moved, y, xs, fe), x))
    out.append(table(["Version", "Coef", "SE", "p", "N"], rows))
    if ":" in x:
        out.append("- Product term: check timing with an event study in code/, not with shifted X.")
    if a.time and x in base.get("est", {}) and base["data"][a.time].nunique() <= 60 and base["data"][a.time].nunique() > 2:
        coefs = {}
        for t in sorted(base["data"][a.time].unique()):
            r = run(df[df[a.time] != t], y, xs, fe)
            if x in r.get("est", {}):
                coefs[t] = r["est"][x]["b"]
        if coefs:
            lo, hi = min(coefs, key=coefs.get), max(coefs, key=coefs.get)
            out.append(f"- Leaving out one {a.time}: coefficient ranges from {fmt(coefs[lo])} (without {lo}) "
                       f"to {fmt(coefs[hi])} (without {hi})")
    if "data" in base and x in base.get("est", {}) and df[x].nunique() > 10:
        d = base["data"]
        others = [c for c in xs if c != x and c not in base["absorbed"]]
        w = demean(d[[y, x] + others].to_numpy(dtype=float), [pd.factorize(d[f])[0] for f in fe])
        ry, rx = w[:, 0], w[:, 1]
        if others:
            Z = w[:, 2:]
            ry = ry - Z @ np.linalg.lstsq(Z, ry, rcond=None)[0]
            rx = rx - Z @ np.linalg.lstsq(Z, rx, rcond=None)[0]
        bins = pd.DataFrame({"x": rx, "y": ry, "g": pd.qcut(rx, 10, labels=False, duplicates="drop")})
        means = bins.groupby("g")[["x", "y"]].mean()
        out.append("\nBinned residuals (look for curvature or one bin driving the slope):\n")
        out.append(table(["Bin", "Mean X residual", "Mean Y residual"],
                         [[i + 1, fmt(r.x), fmt(r.y)] for i, r in enumerate(means.itertuples())]))

    out.append("\n## 6. Mechanism")
    rows = []
    for s in a.split:
        t = df.dropna(subset=[s]).copy()
        numeric = pd.api.types.is_numeric_dtype(t[s])
        if t[s].nunique() == 2:
            t["_high"] = (t[s] == sorted(t[s].unique())[1]).astype(float)
        elif numeric:
            t["_high"] = (t[s] > t[s].median()).astype(float)
        else:
            rows.append([s, "needs a numeric or two-value variable", "", "", "", ""])
            continue
        # Interact every lower-order term too, so the split respects marginality.
        inter = []
        for v in required:
            t[f"_high*{v}"] = t["_high"] * t[v]
            inter.append(f"_high*{v}")
        key = f"_high*{x}"
        r = run(t, y, [key, x] + [v for v in xs if v != x] + ["_high"] + [v for v in inter if v != key], fe)
        est = r.get("est", {})
        if key in est and x in est:
            rows.append([s, fmt(est[x]["b"]), fmt(est[x]["b"] + est[key]["b"]), fmt(est[key]["b"]),
                         fmt(est[key]["p"]), r["n"]])
        else:
            rows.append([s, "n/a", "n/a", "n/a", "n/a", r.get("n", 0)])
    out.append(table(["Split variable", "Low group", "High group", "Difference", "p (difference)", "N"], rows) if rows
               else "- No split variables supplied (--split). Name only splits the mechanism predicts.")
    return out


def read_log(path):
    if not path.exists():
        return []
    lines = [l for l in path.read_text(encoding="utf-8").splitlines() if l.startswith("|")][2:]
    return [[c.strip() for c in l.strip().strip("|").split("|")] for l in lines]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data", required=True)
    p.add_argument("--y", required=True)
    p.add_argument("--x", required=True, help="key regressor; write products as treat:post")
    p.add_argument("--controls", default="")
    p.add_argument("--fe", default="", help="fixed effects, comma separated")
    p.add_argument("--cluster", default="", help="one or two cluster variables")
    p.add_argument("--unit")
    p.add_argument("--time")
    p.add_argument("--sample", default="", help="pandas query that selects the sample")
    p.add_argument("--expected-sign", choices=["+", "-", "?"], default="?")
    p.add_argument("--meaningful", type=float, help="smallest coefficient that would matter economically")
    p.add_argument("--diagnose", action="store_true")
    p.add_argument("--alt-x", default="")
    p.add_argument("--alt-y", default="")
    p.add_argument("--split", default="", help="variables the mechanism says should matter")
    p.add_argument("--holdout", default="", help="pandas query for rows kept out of exploration")
    p.add_argument("--confirm", action="store_true", help="run once on the holdout rows only")
    p.add_argument("--change", choices=CHANGES, default="baseline")
    p.add_argument("--reason", default="")
    p.add_argument("--log", default="logs/spec-log.md")
    p.add_argument("--out", help="also write the report to this file")
    a = p.parse_args()
    for name in ("controls", "fe", "cluster", "alt_x", "alt_y", "split"):
        setattr(a, name, csv_list(getattr(a, name)))
    if len(a.cluster) > 2:
        die("at most two cluster variables")

    log = Path(a.log)
    history = read_log(log)
    if history and not a.confirm and (a.change == "baseline" or not a.reason.strip()):
        die("the log already has attempts: pass --change (not baseline) and --reason")
    holdout_cell = a.holdout.replace("|", " or ") or "none"
    if a.confirm:
        if not a.holdout:
            die("--confirm needs the --holdout query used during exploration")
        if any(r[2] == "confirm" for r in history):
            die("the holdout has already been used once; it cannot confirm anything again")
        if not history or any(r[7] != holdout_cell for r in history):
            die("every earlier attempt must have excluded this same holdout")
        if a.diagnose:
            die("do not diagnose on the holdout")

    df = load(a.data)
    if a.sample:
        df = df.query(a.sample).copy()
    if a.holdout:
        held = df.query(a.holdout).index
        df = (df.loc[held] if a.confirm else df.drop(held)).copy()
    terms = [a.x] + a.controls + a.alt_x + a.alt_y
    for t in terms:
        add_product(df, t)
    a.lower = [t for t in lower_order(a.x) if t not in a.controls]
    for t in a.lower:
        add_product(df, t)
    needed = [a.y] + terms + a.fe + a.cluster + a.split + [c for c in (a.unit, a.time) if c]
    missing = sorted({c for c in needed if c not in df})
    if missing:
        die(f"columns not found: {missing}")
    bad = [c for c in [a.y] + terms + a.lower if not pd.api.types.is_numeric_dtype(df[c])]
    if bad:
        die(f"columns must be numeric: {bad}")
    xs = list(dict.fromkeys([a.x] + a.lower + a.controls))
    # Lower-order terms come first so that the product, not they, is dropped when collinear.
    order = xs[1:] + [a.x] if a.lower else xs

    runs = [0]

    def run(d, y, regs, fe):
        runs[0] += 1
        return ols(d, y, regs, fe, a.cluster)

    base = run(df, a.y, xs, a.fe)
    if a.lower and a.x in base.get("est", {}):
        check = ols(df, a.y, order, a.fe, a.cluster)
        if a.x not in check.get("est", {}):
            base = check
    code, why = verdict(base, a.x, a.expected_sign, a.meaningful)
    spec = f"{a.y} ~ {' + '.join(xs)}" + (f"; FE: {' + '.join(a.fe)}" if a.fe else "") + \
           f"; SE: {'cluster ' + ' + '.join(a.cluster) if a.cluster else 'robust'}"

    if a.confirm and (history[-1][5], history[-1][6]) != (spec, a.sample.replace("|", " or ") or "all rows"):
        die("--confirm must use exactly the specification and sample of the latest attempt")

    out = [f"# {'Confirmation' if a.confirm else 'Diagnosis' if a.diagnose else 'Quick test'}", "",
           f"- Spec: `{spec}`", f"- Sample: `{a.sample or 'all rows'}`; holdout: `{a.holdout or 'none'}`"]
    if a.lower:
        out.append(f"- Lower-order terms added automatically: {', '.join(a.lower)}")
    if base.get("absorbed"):
        out.append(f"- Dropped (absorbed or collinear): {', '.join(base['absorbed'])}")
    e = base.get("est", {}).get(a.x)
    if e:
        out.append(f"- Coefficient {fmt(e['b'])}, SE {fmt(e['se'])}, t {fmt(e['t'])}, p {fmt(e['p'])}, "
                   f"95% interval [{fmt(e['lo'])}, {fmt(e['hi'])}], N {base['n']}")
    out += [f"- **Verdict: {code}**. {why}", ""]
    if a.diagnose:
        out += diagnose(df, a, xs, base, run)

    if not log.exists():
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text(LOG_HEADER, encoding="utf-8")
    phase = "confirm" if a.confirm else "diagnose" if a.diagnose else "explore"
    row = [len(history) + 1, dt.datetime.now().strftime("%Y-%m-%d %H:%M"), phase,
           "confirm" if a.confirm else a.change, a.reason or "first attempt", spec, a.sample or "all rows",
           holdout_cell, base.get("n", 0)] + ([fmt(e["b"]), fmt(e["se"]), fmt(e["p"])] if e else ["n/a"] * 3) + \
          [code, runs[0]]
    with log.open("a", encoding="utf-8") as f:
        f.write("| " + " | ".join(str(c).replace("|", " or ").replace("\n", " ") for c in row) + " |\n")
    total = sum(int(r[13]) for r in history if r[13].isdigit()) + runs[0]
    out += ["", f"Logged as attempt {len(history) + 1} in {log}. Regressions run so far: {total}."]
    report = "\n".join(out)
    print(report)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(report + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
