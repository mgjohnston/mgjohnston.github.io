#!/usr/bin/env python3
"""Is it the whole numbers? Type I error of the median bootstrap on normal draws
(mean 10, SD 3) as decimals, and on the same draws rounded to whole numbers.

Output of the run quoted in the blog post (seed 2026, 3000 experiments, 1000 resamples):

  n     decimals   rounded   medians tied (rounded)
  10      3.53%     2.23%      13.4%
  20      3.63%     1.50%      17.5%
  50      4.33%     1.00%      39.4%
  100     4.30%     0.23%      63.4%
"""
import numpy as np

rng = np.random.default_rng(2026)
NSIM, NBOOT = 3000, 1000

def boot_p(x, y):
    """Port of medianBootstrap() from medianBootstrapToolbox.R."""
    d = np.median(x) - np.median(y)
    bx = np.median(x[rng.integers(0, x.size, (NBOOT, x.size))], axis=1)
    by = np.median(y[rng.integers(0, y.size, (NBOOT, y.size))], axis=1)
    return ((np.abs(bx - by - d) >= abs(d)).sum() + 1) / (NBOOT + 1), d

print("n     decimals   rounded   medians tied (rounded)")
for n in (10, 20, 50, 100):
    rc = rr = tied = 0
    for _ in range(NSIM):
        x, y = rng.normal(10, 3, n), rng.normal(10, 3, n)
        p, _ = boot_p(x, y); rc += p < 0.05
        p, d = boot_p(np.rint(x), np.rint(y)); rr += p < 0.05; tied += d == 0
    print(f"{n:<6d}{100*rc/NSIM:6.2f}%{100*rr/NSIM:9.2f}%{100*tied/NSIM:10.1f}%")
