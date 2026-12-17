#!/usr/bin/env python3
"""Check the C implementations of MWW, Brunner-Munzel and Mood's against scipy.

The bootstrap has no independent reference, so it is verified instead by being a
line-for-line port of medianBootstrap() in the paper's medianBootstrapToolbox.R,
plus the analytic identity checked in degen.py (tied medians => p == 1 exactly).
"""
import subprocess, sys
import numpy as np
from scipy import stats

rng = np.random.default_rng(42)
cases = []
for _ in range(40):
    n1, n2 = int(rng.integers(8, 60)), int(rng.integers(8, 60))
    lam = rng.uniform(2, 14)
    cases.append((rng.poisson(lam, n1) + 1,
                  rng.poisson(lam * rng.uniform(0.5, 1.8), n2) + 1))

with open("cases.txt", "w") as f:
    for x, y in cases:
        f.write(f"{len(x)} {len(y)}\n{' '.join(map(str, x))}\n{' '.join(map(str, y))}\n")

with open("cases.txt") as fin, open("cases_c.txt", "w") as fout:
    subprocess.run(["./validate"], stdin=fin, stdout=fout, check=True)
got = np.atleast_2d(np.loadtxt("cases_c.txt"))

ref = np.array([[
    stats.mannwhitneyu(x, y, alternative="two-sided",
                       method="asymptotic", use_continuity=True).pvalue,
    stats.brunnermunzel(x, y, alternative="two-sided", distribution="t").pvalue,
    stats.median_test(x, y)[1],
] for x, y in cases])

names = ["MWW (R wilcox.test / scipy asymptotic)",
         "Brunner-Munzel (t approximation)",
         "Mood's median test (Yates, ties='below')"]
ok = True
print(f"{len(cases)} random count-data cases\n")
for j, nm in enumerate(names):
    d = np.abs(ref[:, j] - got[:, j]).max()
    good = d < 1e-9
    ok &= good
    print(f"  {nm:44s} max |diff| = {d:.2e}  {'PASS' if good else 'FAIL'}")
print()
sys.exit(0 if ok else 1)
