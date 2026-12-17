#!/usr/bin/env python3
"""The three tests on raw counts in Cheval et al. 2020 PNAS Dataset S1 (Figs S2, S7A, S7B) and
the Ohtsu et al. 2021 bioRxiv supplement (Figs 2+S2, 3a, 3b).
Usage: cheval2020_ohtsu2021.py <pnas.1907799117.sd01.xlsx> <media-6.xlsx>"""
import sys
import numpy as np, pandas as pd
from scipy import stats
CHE, OHT = sys.argv[1], sys.argv[2]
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
# Cheval 2020: wide, header on row 2
f = CHE
seen = set()
for sh in ("Figure S2", "Figure S7A", "Figure S7B"):
    d = pd.read_excel(f, sheet_name=sh, header=1)
    g = {str(c).strip(): pd.to_numeric(d[c], errors="coerce").dropna().to_numpy() for c in d.columns if not str(c).startswith("Unnamed")}
    print(sh, {k: v.size for k, v in g.items()})
    genos = sorted({k.rsplit("-", 1)[0] for k in g})
    for ge in genos:
        if ge.lower() == "col0" and "col0" in seen: continue
        add("Cheval 2020", sh, "treatment v mock", ge + "-control", ge + "-chitin", g[ge + "-control"], g[ge + "-chitin"])
        if ge.lower() != "col0": add("Cheval 2020", sh, "mock v mock", "col0-control", ge + "-control", g["col0-control"], g[ge + "-control"])
    seen.add("col0")
# Ohtsu 2021 preprint: long
f = OHT
d = pd.read_excel(f, sheet_name="Fig 3b"); d["Genotype"] = d["Genotype"].astype(str).str.strip()
g = {k: pd.to_numeric(v["cells"], errors="coerce").dropna().to_numpy() for k, v in d.groupby("Genotype")}
print("Fig 3b", {k: v.size for k, v in g.items()})
ref = [k for k in g if k.lower().startswith("col")][0]
for k in sorted(g):
    if k != ref: add("Ohtsu 2021", "Fig 3b (normalised)", "line v Col-0", ref, k, g[ref], g[k])
for sh, val in (("Fig 2+S2", "GFPmobility"), ("Fig 3a", "dTmove")):
    d = pd.read_excel(f, sheet_name=sh); d["ID"] = d["ID"].astype(str).str.strip(); d["Type"] = d["Type"].astype(str).str.strip()
    g = {k: pd.to_numeric(v[val], errors="coerce").dropna().to_numpy() for k, v in d.groupby("ID")}
    ty = d.groupby("ID")["Type"].first()
    print(sh, {k: (v.size, np.median(v)) for k, v in g.items()})
    for k in sorted(g):
        if ty[k] == "EXP": add("Ohtsu 2021", sh, "effector v GFP (my choice)", "GFP", k, g["GFP"], g[k])
out = pd.DataFrame(rows); out.to_csv("census_cheval2020_ohtsu2021.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
print(out.drop(columns=["study"]).round(4).to_string(index=False))
for c in ("p_boot", "p_mood", "p_mww", "p_meanboot"): out[c[2:]] = out[c] < 0.05
out["mww_only"] = out.mww & ~out.boot; out["boot_only"] = out.boot & ~out.mww
print(out.groupby(["study", "sheet", "kind"]).agg(n=("tied", "size"), tied=("tied", "sum"), boot=("boot", "sum"), mood=("mood", "sum"), mww=("mww", "sum"), meanboot=("meanboot", "sum"), mww_only=("mww_only", "sum"), boot_only=("boot_only", "sum")))
