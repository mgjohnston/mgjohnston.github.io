# Replication: statistical behaviour of `medianBootstrap` on count data

Code to reproduce the simulation results discussed against

> Johnston MG & Faulkner C (2021). *A bootstrap approach is a superior statistical
> method for the comparison of non-normal data with differing variances.*
> New Phytologist 230(1):23-26. doi:10.1111/nph.17159

The letter's own simulations draw from continuous distributions (`rnorm`,
`rbeta`). The method is used on **integer cell counts and layer counts**. This
repeats the type I error analysis on count data, adds a power analysis, and adds
Mood's median test — the one comparator in this set that is actually a test of
medians rather than of stochastic equality.

## Run it

```bash
./run.sh                 # ~1 minute on two cores
```

Requires `gcc` (OpenMP optional) and Python with `numpy`, `pandas`, `scipy`,
`openpyxl`. Override defaults with environment variables:

```bash
NSIM=20000 NBOOT=5000 OMP_NUM_THREADS=8 ./run.sh
```

`RawData.xlsx` is the file from the paper's own repository
(github.com/faulknerfalcons/Johnston-2020-Bootstrap); the underlying data are
from Cheval et al. 2020 and Diao et al. 2018 under CC BY 4.0.

## Files

| file | what it does |
|---|---|
| `prep.py` | builds `dists.txt`: eight count distributions, median-matched where the null must hold |
| `tests.c` | `median_bootstrap`, `hl_bootstrap`, `mww_test`, `bm_test`, `mood_test`, `hodges_lehmann` |
| `sim.c` | type I error (scenarios A–D) and power (P) for all four tests → `results.csv` |
| `hl.c` | median vs Hodges-Lehmann statistic in the same centred bootstrap → `results_hl.csv` |
| `check_tests.py` | verifies MWW / Brunner-Munzel / Mood's against `scipy` on 40 random count cases |
| `degen.py` | the tied-median degeneracy, on the paper's own Fig 1c/1d data |
| `validate.c` | thin stdin/stdout harness used by `check_tests.py` |
| `near_ties.py` | what the bootstrap's p-value does when the two sample medians are tied or a cell apart (not part of `run.sh`) |
| `rounding_check.py` | the same normal draws as decimals and rounded to whole numbers (not part of `run.sh`) |
| `decimals.py` | the five scenarios again on smoothed (decimal) versions of the same populations, medians matched exactly → `results_decimals.csv` (needs `dists.txt` from `prep.py`; not part of `run.sh`) |
| `plot.py` | draws the blog post's figure from `results.csv` (needs `matplotlib`) |
| `census/` | the three tests on every two-group comparison in seven published datasets; see its own README (not part of `run.sh`) |

## Scenarios

In A–D both populations have **equal medians**, so every rejection is a type I
error for the null the paper is testing. P has a real median shift.

| | populations | why |
|---|---|---|
| A | Cheval mock vs mock | distributions identical; the strictest null |
| B | Cheval mock vs chitin shifted +4 | equal medians, real shapes and variances differ |
| C | Poisson(10) vs NegBin(median 10, var 50) | equal medians, 5× variance ratio |
| D | Diao layer counts, Col-0 vs atfh2-1 | equal medians (both 2), only 4 distinct values |
| P | Diao cell counts, Col-0 vs atfh2-1 | true medians 5 vs 8 — power |

## What it shows

1. **`median_bootstrap` returns p = 1 exactly whenever the two sample medians
   tie.** `above <- sum(abs(boots) >= abs(mediandiff))` with `mediandiff == 0`
   makes every comparison true, so `above == N`. In the simulation the
   "p == 1" column equals the "tied" column in every cell. On the paper's own
   Fig 1d layer data the result is `p = 1.0000`, which is why that panel
   compares means.

2. **It is strongly conservative on count data, and more so as n grows** — about
   0.5% type I error at n = 100 under scenario A, against a nominal 5%. The tie
   rate rises with n because the sample median concentrates on the integer
   population median.

3. **The cost is power**: roughly 60% vs 93% for MWW at n = 100 in scenario P.

4. **Mood's median test** calibrates correctly under scenario A (4.4% at
   n = 100) and recovers most of the power (89%), but reaches 7.4–7.6% under
   scenarios B and C, so it inherits a milder form of the problem the letter
   identifies in MWW.

5. **A Hodges-Lehmann statistic does not fix it** (`hl.c`): type I error only
   moves from about 1.2% to 2.9% at n = 20 and power is *worse* below n = 50. So the
   conservatism is not only lattice ties — the non-studentised centred bootstrap
   is conservative here regardless of statistic. Hall & Wilson's (1991) second
   recommendation, studentising the statistic, is the thing left to try.

## Reproducibility

RNG is xoshiro256++, seeded from `(scenario, n, thread)`. Results are exactly
reproducible for a fixed thread count; set `OMP_NUM_THREADS=1` for a run that is
independent of machine. Monte Carlo error on a 5% rate at `NSIM=4000` is about
±0.35 percentage points (1 s.e.).

`check_tests.py` is the correctness gate for the three reference tests. The
bootstrap itself has no external reference, so it is verified by being a
line-for-line port of `medianBootstrap()` in `medianBootstrapToolbox.R` and by
the analytic tie identity in `degen.py`.
