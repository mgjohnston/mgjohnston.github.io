/* common.h -- RNG, integer median, inverse-CDF sampling, distribution tables. */
#ifndef COMMON_H
#define COMMON_H
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

#define KMAX 401          /* support 0..400 counts */
#define MAXTAB 16

/* ---------- xoshiro256++ ---------- */
typedef struct { uint64_t s[4]; } RNG;
static inline uint64_t rotl64(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static inline uint64_t rng_next(RNG *r) {
    uint64_t *s = r->s, res = rotl64(s[0] + s[3], 23) + s[0], t = s[1] << 17;
    s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3]; s[2] ^= t; s[3] = rotl64(s[3], 45);
    return res;
}
static inline double rng_u01(RNG *r) { return (rng_next(r) >> 11) * 0x1.0p-53; }
/* uniform integer in [0,n) -- Lemire multiply-shift */
static inline uint32_t rng_below(RNG *r, uint32_t n) {
    return (uint32_t)(((rng_next(r) >> 32) * (uint64_t)n) >> 32);
}
static inline void rng_seed(RNG *r, uint64_t x) {
    for (int i = 0; i < 4; i++) {                 /* splitmix64 */
        x += 0x9E3779B97F4A7C15ULL; uint64_t z = x;
        z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
        z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
        r->s[i] = z ^ (z >> 31);
    }
}

/* ---------- median of a small integer vector, via scratch histogram ----------
   h must be an all-zero array of length KMAX; it is left all-zero on return.
   Matches R's median(): mean of the two central order statistics when n even. */
static inline double median_int(const int *b, int n, int *h) {
    int lo = b[0], hi = b[0];
    for (int i = 0; i < n; i++) { int v = b[i]; h[v]++; if (v < lo) lo = v; if (v > hi) hi = v; }
    int k1 = (n + 1) / 2, k2 = n / 2 + 1, cum = 0, v1 = -1, v2 = -1;
    for (int v = lo; v <= hi; v++) {
        if (!h[v]) continue;
        cum += h[v];
        if (v1 < 0 && cum >= k1) v1 = v;
        if (cum >= k2) { v2 = v; break; }
    }
    for (int i = 0; i < n; i++) h[b[i]] = 0;
    return 0.5 * (v1 + v2);
}

/* ---------- distribution tables ---------- */
typedef struct { int n; char name[MAXTAB][32]; double cdf[MAXTAB][KMAX]; } Dists;

static void dists_load(Dists *d, const char *path) {
    FILE *f = fopen(path, "r");
    if (!f) { fprintf(stderr, "cannot open %s (run prep.py first)\n", path); exit(1); }
    int k;
    if (fscanf(f, "%d %d", &d->n, &k) != 2) { fprintf(stderr, "bad header\n"); exit(1); }
    if (k != KMAX) { fprintf(stderr, "support mismatch: %d vs %d\n", k, KMAX); exit(1); }
    for (int i = 0; i < d->n; i++) {
        if (fscanf(f, "%31s", d->name[i]) != 1) { fprintf(stderr, "bad name\n"); exit(1); }
        double s = 0, v;
        for (int j = 0; j < KMAX; j++) {
            if (fscanf(f, "%lf", &v) != 1) { fprintf(stderr, "bad pmf\n"); exit(1); }
            s += v; d->cdf[i][j] = s;
        }
        d->cdf[i][KMAX - 1] = 1.0;
    }
    fclose(f);
}
static int dists_find(const Dists *d, const char *s) {
    for (int i = 0; i < d->n; i++) if (!strcmp(d->name[i], s)) return i;
    fprintf(stderr, "no distribution named '%s'\n", s); exit(1);
}
/* inverse-CDF sampling */
static inline void dists_draw(const double *cdf, int *out, int n, RNG *r) {
    for (int i = 0; i < n; i++) {
        double u = rng_u01(r); int a = 0, b = KMAX - 1;
        while (a < b) { int m = (a + b) / 2; if (cdf[m] < u) a = m + 1; else b = m; }
        out[i] = a;
    }
}
#endif
