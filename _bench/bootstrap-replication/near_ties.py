#!/usr/bin/env python3
"""What the median bootstrap does when the two sample medians are close.

Both groups are drawn from the Cheval et al. (2020) mock cell counts, so there is
nothing to find. Output of the run quoted in the blog post (seed 7, 2500 experiments):

  n=20:  tied 13.0%, significant 1.32%
    medians 0.5-1 apart:  33.5% of experiments, smallest p 0.503, significant 0.0%
    medians 1.5-2 apart:  24.4% of experiments, smallest p 0.192, significant 0.0%
    medians 2.5-3 apart:  15.1% of experiments, smallest p 0.074, significant 0.0%
    medians >3 apart:     14.0% of experiments, smallest p 0.003, significant 9.5%
  n=100: tied 48.6%, significant 0.32%
    medians 0.5-1 apart:  31.7% of experiments, smallest p 0.346, significant 0.0%
    medians 1.5-2 apart:  18.3% of experiments, smallest p 0.029, significant 0.2%
    medians 2.5-3 apart:   1.4% of experiments, smallest p 0.027, significant 17.1%
"""
import argparse
import numpy as np, pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--xlsx", default="RawData.xlsx")
a = ap.parse_args()
rng = np.random.default_rng(7)
NSIM, NBOOT = 2500, 1000

chev = pd.read_excel(a.xlsx, sheet_name="Cheval - S2 - count")
mock = chev.loc[chev.treatment == "Mock", "movement"].to_numpy(int)

def boot_p(x, y):
    d = np.median(x) - np.median(y)
    bx = np.median(x[rng.integers(0, x.size, (NBOOT, x.size))], axis=1)
    by = np.median(y[rng.integers(0, y.size, (NBOOT, y.size))], axis=1)
    return ((np.abs(bx - by - d) >= abs(d)).sum() + 1) / (NBOOT + 1), abs(d)

for n in (20, 100):
    res = np.array([boot_p(rng.choice(mock, n), rng.choice(mock, n)) for _ in range(NSIM)])
    p, d = res[:, 0], res[:, 1]
    print(f"n={n}: tied {100*(d == 0).mean():.1f}%, significant {100*(p < 0.05).mean():.2f}%")
    for lo, hi, lab in [(0.5, 1, "0.5-1"), (1.5, 2, "1.5-2"), (2.5, 3, "2.5-3"), (3.5, 999, ">3")]:
        m = (d >= lo) & (d <= hi)
        if m.any():
            print(f"  medians {lab} apart: {100*m.mean():5.1f}% of experiments, "
                  f"smallest p {p[m].min():.3f}, significant {100*(p[m] < 0.05).mean():.1f}%")
