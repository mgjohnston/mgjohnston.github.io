#!/usr/bin/env python3
"""Build dists.txt: the count distributions the C simulation samples from.

Four come straight from the empirical data in the paper's RawData.xlsx; two are
parametric. Scenarios A-D all need the two populations to have EQUAL medians, so
that any rejection is a type I error for the null "medians are equal".

  mock        Cheval et al. 2020 Fig S2, mock          (median 10)
  chit_shift  same, chitin, shifted +4                 (median 10, different shape/variance)
  pois10      Poisson(10)                              (median 10, var 10)
  nb50        negative binomial tuned to median 10     (median 10, var 50)
  layerCol    Diao et al. 2018 Fig 2c, Col-0 layers    (median 2)
  layerFh2    same, atfh2-1 layers                     (median 2)
  diaoCol     Diao et al. 2018 Fig 2d, Col-0 counts    (median 5)  } true shift,
  diaoFh2     same, atfh2-1 counts                     (median 8)  } used for power
"""
import argparse, sys
import numpy as np, pandas as pd
from scipy import stats

K = 401  # support 0..400, must match KMAX in common.h

ap = argparse.ArgumentParser()
ap.add_argument("--xlsx", default="RawData.xlsx",
                help="RawData.xlsx from the Johnston-2020-Bootstrap repo")
ap.add_argument("--out", default="dists.txt")
a = ap.parse_args()

chev  = pd.read_excel(a.xlsx, sheet_name="Cheval - S2 - count")
diaoC = pd.read_excel(a.xlsx, sheet_name="Diao - 2D - count")
diaoL = pd.read_excel(a.xlsx, sheet_name="Diao - 2C - layers")

mock = chev.loc[chev.treatment == "Mock",    "movement"].to_numpy(int)
chit = chev.loc[chev.treatment == "Chitin",  "movement"].to_numpy(int)
col  = diaoC.loc[diaoC.genotype == "Col-0",   "movement"].to_numpy(int)
fh2  = diaoC.loc[diaoC.genotype == "atfh2-1", "movement"].to_numpy(int)
lcol = diaoL.loc[diaoL.genotype == "Col-0",   "movement"].to_numpy(int)
lfh2 = diaoL.loc[diaoL.genotype == "atfh2-1", "movement"].to_numpy(int)

# shift chitin bodily so its median matches mock exactly
shift = int(np.median(mock) - np.median(chit))
chit_shift = chit + shift

# negative binomial with median exactly 10 and variance as close to 50 as possible
def nb_pmf(mu, size):
    return stats.nbinom.pmf(np.arange(K), size, size / (size + mu))

best = None
for mu in np.arange(9.0, 13.0, 0.005):
    if 50.0 <= mu:
        continue
    size = mu * mu / (50.0 - mu)                 # var = mu + mu^2/size = 50
    pm = nb_pmf(mu, size)
    if int(np.searchsorted(np.cumsum(pm), 0.5)) == 10:
        v = mu + mu * mu / size
        if best is None or abs(v - 50) < abs(best[2] - 50):
            best = (mu, size, v)
if best is None:
    sys.exit("no negative binomial with median 10 found")
mu, size, _ = best

def empirical(v):
    p = np.zeros(K)
    np.add.at(p, v, 1.0)
    return p / p.sum()

tables = {
    "mock":       empirical(mock),
    "chit_shift": empirical(chit_shift),
    "pois10":     stats.poisson.pmf(np.arange(K), 10.0),
    "nb50":       nb_pmf(mu, size),
    "layerCol":   empirical(lcol),
    "layerFh2":   empirical(lfh2),
    "diaoCol":    empirical(col),
    "diaoFh2":    empirical(fh2),
}
tables = {k: v / v.sum() for k, v in tables.items()}

with open(a.out, "w") as f:
    f.write(f"{len(tables)} {K}\n")
    for k, v in tables.items():
        f.write(k + "\n" + " ".join(f"{x:.12g}" for x in v) + "\n")

xs = np.arange(K)
print(f"chitin shifted by +{shift} to match mock's median\n")
print(f"{'table':12s} {'median':>7s} {'mean':>8s} {'var':>8s}")
for k, v in tables.items():
    med = int(np.searchsorted(np.cumsum(v), 0.5))
    m = (v * xs).sum()
    print(f"{k:12s} {med:7d} {m:8.2f} {(v * (xs - m) ** 2).sum():8.2f}")
print(f"\nwrote {a.out}")
