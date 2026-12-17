#!/usr/bin/env python3
"""The five count scenarios again, as decimals.

Each population in dists.txt (built by prep.py) is smoothed by adding uniform
noise of up to half a unit either way to every count, which gives a continuous
distribution of the same shape. In the four null scenarios the second group is
then shifted by a constant so that the two population medians are exactly equal;
in the power scenario nothing is shifted. The three tests are the same as in
sim.c: medianBootstrap (port of the R), Mood's median test (scipy defaults) and
MWW (normal approximation with continuity correction).

Usage: python3 decimals.py [nsim] [nboot]   (defaults 4000 1000)
Writes results_decimals.csv. Needs dists.txt: run prep.py first.
"""
import sys
from multiprocessing import Pool
import numpy as np
from scipy import stats

NSIM  = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
NBOOT = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
NVALS = (10, 15, 20, 30, 50, 100)
SCEN = [  # label, table a, table b, null is true
    ("A identical (mock vs mock)",                   "mock",     "mock",       1),
    ("B median-matched real shapes (mock/chitin)",   "mock",     "chit_shift", 1),
    ("C median-matched var 10 vs 50 (Pois vs NB)",   "pois10",   "nb50",       1),
    ("D layer counts, medians matched (Col-0/atfh2)", "layerCol", "layerFh2",   1),
    ("P POWER: Diao counts",                         "diaoCol",  "diaoFh2",    0),
]

def load(path="dists.txt"):
    with open(path) as f:
        n, k = map(int, f.readline().split())
        return {f.readline().strip(): np.array(f.readline().split(), float) for _ in range(n)}

def smooth_median(pmf):
    """Median of (count + uniform(-0.5, 0.5))."""
    c = np.cumsum(pmf)
    k = int(np.searchsorted(c, 0.5))
    below = c[k - 1] if k else 0.0
    return k - 0.5 + (0.5 - below) / pmf[k]

def boot_p(x, y, rng):
    d = np.median(x) - np.median(y)
    bx = np.median(x[rng.integers(0, x.size, (NBOOT, x.size))], axis=1)
    by = np.median(y[rng.integers(0, y.size, (NBOOT, y.size))], axis=1)
    return ((np.abs(bx - by - d) >= abs(d)).sum() + 1) / (NBOOT + 1)

def run(job):
    si, n = job
    label, a, b, h0 = SCEN[si]
    D = load()
    pa, pb = D[a] / D[a].sum(), D[b] / D[b].sum()
    ma, mb = smooth_median(pa), smooth_median(pb)
    shift = (ma - mb) if h0 else 0.0
    rng = np.random.default_rng([2026, si, n])
    K = np.arange(pa.size)
    rb = rm = rw = 0
    for _ in range(NSIM):
        x = rng.choice(K, n, p=pa) + rng.uniform(-0.5, 0.5, n)
        y = rng.choice(K, n, p=pb) + rng.uniform(-0.5, 0.5, n) + shift
        rb += boot_p(x, y, rng) < 0.05
        rm += stats.median_test(x, y)[1] < 0.05
        rw += stats.mannwhitneyu(x, y, alternative="two-sided", method="asymptotic",
                                 use_continuity=True).pvalue < 0.05
    return (label, h0, n, ma, mb + shift, 100 * rb / NSIM, 100 * rm / NSIM, 100 * rw / NSIM)

if __name__ == "__main__":
    jobs = [(si, n) for si in range(len(SCEN)) for n in NVALS]
    with Pool() as pool:
        res = pool.map(run, jobs, chunksize=1)
    print(f"nsim={NSIM}  nboot={NBOOT}  alpha=0.05   (decimals: smoothed counts, medians matched exactly)\n")
    print(f"{'scenario':47s} {'n':>5s} {'boot':>7s} {'Mood':>7s} {'MWW':>7s}   medians")
    with open("results_decimals.csv", "w") as f:
        f.write("scenario,h0_true,n,nsim,nboot,median_a,median_b,boot_pct,mood_pct,mww_pct\n")
        last = None
        for label, h0, n, ma, mb, b, m, w in res:
            print(f"{label if label != last else '':47s} {n:5d} {b:7.2f} {m:7.2f} {w:7.2f}   {ma:.3f} vs {mb:.3f}")
            f.write(f'"{label}",{h0},{n},{NSIM},{NBOOT},{ma:.4f},{mb:.4f},{b:.4f},{m:.4f},{w:.4f}\n')
            last = label
