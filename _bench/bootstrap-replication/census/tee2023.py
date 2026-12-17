#!/usr/bin/env python3
"""Run the three tests on every treatment-vs-mock (or mutant-vs-wild-type) comparison of
cell counts in the supplementary datasets of Tee et al. 2023 (PNAS e2216397120).
Usage: census.py <dir with pnas.2216397120.sd0*.xlsx> [out.csv]"""
import sys, glob, hashlib
import numpy as np, pandas as pd
from scipy import stats

rng = np.random.default_rng(2026)
NBOOT = 5000

def boot_p(x, y, stat=np.median):
    d = stat(x) - stat(y)
    bx = stat(x[rng.integers(0, x.size, (NBOOT, x.size))], axis=1)
    by = stat(y[rng.integers(0, y.size, (NBOOT, y.size))], axis=1)
    return ((np.abs(bx - by - d) >= abs(d)).sum() + 1) / (NBOOT + 1)

rows, seen = [], set()
for f in sorted(glob.glob(sys.argv[1] + "/*pnas.2216397120.sd0*.xlsx")):
    x = pd.ExcelFile(f)
    for sh in x.sheet_names:
        d = x.parse(sh, header=None)
        if "number of cells" not in str(d.iloc[0, 0]).lower():
            continue
        cols = {str(d.iloc[1, j]).strip(): pd.to_numeric(d.iloc[2:, j], errors="coerce").dropna().to_numpy(float)
                for j in range(d.shape[1])}
        pairs = []
        if all("_" in c for c in cols):                       # genotype_treatment
            for c in cols:
                g, t = c.rsplit("_", 1)
                if t != "mock" and f"{g}_mock" in cols:
                    pairs.append((f"{g}_mock", c))
        else:                                                 # genotypes against the first column
            first = next(iter(cols))
            pairs = [(first, c) for c in cols if c != first]
        for a, b in pairs:
            xa, xb = cols[a], cols[b]
            key = hashlib.md5(np.sort(xa).tobytes() + b"|" + np.sort(xb).tobytes()).hexdigest()
            if key in seen:
                continue
            seen.add(key)
            ma, mb = np.median(xa), np.median(xb)
            rows.append(dict(sheet=sh.replace("Dataset ", ""), control=a, test=b, n_control=xa.size, n_test=xb.size,
                             median_control=ma, median_test=mb, tied=bool(ma == mb),
                             mean_control=xa.mean(), mean_test=xb.mean(),
                             p_boot=boot_p(xa, xb), p_meanboot=boot_p(xa, xb, np.mean),
                             p_mood=stats.median_test(xa, xb)[1],
                             p_mww=stats.mannwhitneyu(xa, xb, method="asymptotic").pvalue))
R = pd.DataFrame(rows)
pd.set_option("display.width", 250)
print(R.to_string(index=False, float_format=lambda v: f"{v:.4g}"))
s = lambda c: int((R[c] < 0.05).sum())
print(f"\n{len(R)} comparisons; sample medians tied in {int(R.tied.sum())}")
print(f"significant at 0.05: bootstrap {s('p_boot')}, Mood's {s('p_mood')}, MWW {s('p_mww')}, mean bootstrap {s('p_meanboot')}")
print("MWW < 0.05 but bootstrap >= 0.05:", int(((R.p_mww < .05) & (R.p_boot >= .05)).sum()),
      "| bootstrap < 0.05 but MWW >= 0.05:", int(((R.p_boot < .05) & (R.p_mww >= .05)).sum()))
print("Mood < 0.05 but bootstrap >= 0.05:", int(((R.p_mood < .05) & (R.p_boot >= .05)).sum()),
      "| bootstrap < 0.05 but Mood >= 0.05:", int(((R.p_boot < .05) & (R.p_mood >= .05)).sum()))
if len(sys.argv) > 2:
    R.to_csv(sys.argv[2], index=False)
