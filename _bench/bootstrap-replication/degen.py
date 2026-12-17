#!/usr/bin/env python3
"""The tied-median degeneracy, on the paper's own Figure 1 data.

medianBootstrap computes  above <- sum(abs(boots) >= abs(mediandiff)).
If the two sample medians are equal then mediandiff == 0, every |boot| >= 0 is
true, above == N, and the function returns (N+1)/(N+1) = 1 exactly -- whatever
the data say. Layer counts take only 4 distinct values, so this is not a corner
case there: it is the normal outcome.
"""
import argparse
import numpy as np, pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--xlsx", default="RawData.xlsx")
ap.add_argument("--nboot", type=int, default=5000)
ap.add_argument("--seed", type=int, default=1)
a = ap.parse_args()
rng = np.random.default_rng(a.seed)

def centred_bootstrap(d1, d2, stat, N):
    """Port of medianBootstrap()/meanBootstrap() from medianBootstrapToolbox.R."""
    obs = stat(d1) - stat(d2)
    boots = np.array([stat(rng.choice(d1, d1.size, replace=True))
                      - stat(rng.choice(d2, d2.size, replace=True)) - obs
                      for _ in range(N)])
    above = int((np.abs(boots) >= abs(obs)).sum())
    return (above + 1) / (N + 1), obs

L = pd.read_excel(a.xlsx, sheet_name="Diao - 2C - layers")
C = pd.read_excel(a.xlsx, sheet_name="Diao - 2D - count")

for label, df in [("Diao layers  (paper Fig 1d)", L), ("Diao counts  (paper Fig 1c)", C)]:
    x = df.loc[df.genotype == "Col-0",   "movement"].to_numpy(int)
    y = df.loc[df.genotype == "atfh2-1", "movement"].to_numpy(int)
    pm, om = centred_bootstrap(x, y, np.median, a.nboot)
    pu, ou = centred_bootstrap(x, y, np.mean,   a.nboot)
    print(f"{label}   n = {x.size}, {y.size}")
    print(f"   medians {np.median(x):5.2f} vs {np.median(y):5.2f}"
          f"   diff {om:+.2f}   medianBootstrap p = {pm:.4f}")
    print(f"   means   {x.mean():5.2f} vs {y.mean():5.2f}"
          f"   diff {ou:+.2f}   meanBootstrap   p = {pu:.4f}\n")
