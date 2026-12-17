#!/usr/bin/env python3
"""The three tests on raw bombardment counts (cells showing GFP per site) deposited with
Tee et al. 2026 EMBO Reports (Fig 1C) and Raven et al. 2025 bioRxiv (Dataset S2).
Usage: tee2026_raven2025.py <Figure_1C.xlsx> <media-2.xlsx>"""
import sys, itertools
import numpy as np, pandas as pd
from scipy import stats
T26, RAV = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(2026)
NBOOT = 20000
def boot_p(x, y, f=np.median):
    d = f(x) - f(y)
    bx = f(x[rng.integers(0, x.size, (NBOOT, x.size))], axis=1)
    by = f(y[rng.integers(0, y.size, (NBOOT, y.size))], axis=1)
    return ((np.abs(bx - by - d) >= abs(d)).sum() + 1) / (NBOOT + 1)
rows = []
def add(study, sheet, kind, a, b, x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    try: pm = stats.median_test(x, y)[1]
    except ValueError: pm = 1.0
    rows.append(dict(study=study, sheet=sheet, kind=kind, comparison=f"{a} v {b}", n1=x.size, n2=y.size,
                median1=np.median(x), median2=np.median(y), mean1=round(x.mean(), 2), mean2=round(y.mean(), 2),
                tied=bool(np.median(x) == np.median(y)),
                p_boot=boot_p(x, y), p_meanboot=boot_p(x, y, np.mean), p_mood=pm,
                p_mww=stats.mannwhitneyu(x, y, method="asymptotic").pvalue))
# Tee 2026 Fig 1C: wide
t = pd.read_excel(T26, sheet_name="Figure_1C")
g = {str(c).strip(): pd.to_numeric(t[c], errors="coerce").dropna().to_numpy() for c in t.columns}
print({k: (v.size, np.median(v)) for k, v in g.items()})
for a, b in itertools.combinations(list(g), 2):
    ga, gb = a.rsplit("_", 1), b.rsplit("_", 1)
    kind = "treatment v mock" if ga[0] == gb[0] else ("mock v mock" if ga[1] == gb[1] == "DMSO" else "other pair")
    add("Tee 2026", "Figure_1C", kind, a, b, g[a], g[b])
# Raven 2025: long
xl = pd.ExcelFile(RAV)
for sh in xl.sheet_names:
    d = xl.parse(sh)
    val = d.columns[-1]
    keys = [c for c in d.columns[:-1]]
    for c in keys: d[c] = d[c].astype(str).str.strip().str.lower()
    d[val] = pd.to_numeric(d[val], errors="coerce"); d = d.dropna(subset=[val])
    grp = {k if isinstance(k, tuple) else (k,): v[val].to_numpy() for k, v in d.groupby(keys)}
    print(sh, {k: v.size for k, v in grp.items()})
    for a, b in itertools.combinations(sorted(grp), 2):
        if len(a) == 2:
            tcol = keys.index([k for k in keys if "treat" in k.lower()][0]); ocol = 1 - tcol
            if a[ocol] == b[ocol] and "mock" in (a[tcol], b[tcol]): kind = "treatment v mock"
            elif a[tcol] == b[tcol] == "mock": kind = "mock v mock"
            else: continue
        else: kind = "genotype"
        add("Raven 2025", sh, kind, "/".join(a), "/".join(b), grp[a], grp[b])
out = pd.DataFrame(rows); out.to_csv("census_tee2026_raven2025.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
print(out.drop(columns=["study"]).round(4).to_string(index=False))
for c in ("p_boot", "p_mood", "p_mww", "p_meanboot"): out[c[2:]] = out[c] < 0.05
print(out.groupby(["study", "kind"]).agg(n=("tied", "size"), tied=("tied", "sum"), boot=("boot", "sum"), mood=("mood", "sum"), mww=("mww", "sum"), meanboot=("meanboot", "sum")))
print("MWW only:", ((out.mww) & (~out.boot)).sum(), " boot only:", ((out.boot) & (~out.mww)).sum())
