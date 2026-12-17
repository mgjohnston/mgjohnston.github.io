/* tests.h -- the four two-sample tests compared in this replication.
   cx, cy are all-zero scratch arrays of length KMAX, left all-zero on return. */
#ifndef TESTS_H
#define TESTS_H
#include "common.h"

/* Johnston & Faulkner (2021) medianBootstrap -- line-for-line port of the R. */
double median_bootstrap(const int *x, int nx, const int *y, int ny,
                        int NB, RNG *r, int *h, int *bx, int *by);

/* Same centred bootstrap but with a Hodges-Lehmann location-shift statistic. */
double hl_bootstrap(const int *x, int nx, const int *y, int ny,
                    int NB, RNG *r, int *hx, int *hy, long *cnt, int *bx, int *by);

/* R wilcox.test: normal approximation, tie correction, continuity correction. */
double mww_test(const int *x, int n1, const int *y, int n2, int *cx, int *cy);

/* Brunner-Munzel, t approximation (as lawstat::brunner.munzel.test). */
double bm_test(const int *x, int n1, const int *y, int n2, int *cx, int *cy);

/* Mood's median test: pooled median, 2x2 Pearson chi-sq with Yates.
   Ties counted with "below", matching scipy.stats.median_test defaults. */
double mood_test(const int *x, int n1, const int *y, int n2, int *cx, int *cy);

/* Hodges-Lehmann estimator: median of all pairwise x_i - y_j. */
double hodges_lehmann(const int *x, int n1, const int *y, int n2,
                      int *hx, int *hy, long *cnt);
#endif
