/* tests.c -- implementations. MWW, Brunner-Munzel and Mood's are checked
   against scipy to ~1e-11 by check_tests.py. */
#include "tests.h"

/* ---------- distribution functions ---------- */
static double betacf(double a, double b, double x) {
    const int M = 200; const double EPS = 3e-14, FPMIN = 1e-300;
    double qab = a + b, qap = a + 1, qam = a - 1, c = 1, d = 1 - qab * x / qap;
    if (fabs(d) < FPMIN) d = FPMIN;
    d = 1 / d; double h = d;
    for (int m = 1; m <= M; m++) {
        int m2 = 2 * m;
        double aa = m * (b - m) * x / ((qam + m2) * (a + m2));
        d = 1 + aa * d; if (fabs(d) < FPMIN) d = FPMIN;
        c = 1 + aa / c;  if (fabs(c) < FPMIN) c = FPMIN;
        d = 1 / d; h *= d * c;
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2));
        d = 1 + aa * d; if (fabs(d) < FPMIN) d = FPMIN;
        c = 1 + aa / c;  if (fabs(c) < FPMIN) c = FPMIN;
        d = 1 / d; double del = d * c; h *= del;
        if (fabs(del - 1) < EPS) break;
    }
    return h;
}
static double betai(double a, double b, double x) {
    if (x <= 0) return 0; if (x >= 1) return 1;
    double bt = exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * log(x) + b * log(1 - x));
    if (x < (a + 1) / (a + b + 2)) return bt * betacf(a, b, x) / a;
    return 1 - bt * betacf(b, a, 1 - x) / b;
}
static double pt_two_sided(double t, double df) {
    if (!(df > 0) || !isfinite(t)) return 1.0;
    return betai(0.5 * df, 0.5, df / (df + t * t));
}
static double pnorm(double z) { return 0.5 * erfc(-z * M_SQRT1_2); }

/* ---------- medianBootstrap (Johnston & Faulkner 2021) ----------
   R original:
     mediandiff <- median(data1)-median(data2)
     boots <- replicate(N, median(sample(data1,...,TRUE)) -
                           median(sample(data2,...,TRUE)) - mediandiff)
     above <- sum(abs(boots) >= abs(mediandiff))
     p <- (above+1)/(N+1)
   Note: when mediandiff == 0 every |boot| >= 0, so above == N and p == 1 exactly. */
double median_bootstrap(const int *x, int nx, const int *y, int ny,
                        int NB, RNG *r, int *h, int *bx, int *by) {
    double d = median_int(x, nx, h) - median_int(y, ny, h), ad = fabs(d);
    int above = 0;
    for (int b = 0; b < NB; b++) {
        for (int i = 0; i < nx; i++) bx[i] = x[rng_below(r, nx)];
        for (int i = 0; i < ny; i++) by[i] = y[rng_below(r, ny)];
        if (fabs(median_int(bx, nx, h) - median_int(by, ny, h) - d) >= ad) above++;
    }
    return (double)(above + 1) / (double)(NB + 1);
}

/* ---------- Hodges-Lehmann: median of all n1*n2 pairwise differences ----------
   Computed by convolving the two count histograms, so cost is O(range^2)
   rather than O(n1*n2*log) -- exact, not an approximation.
   cnt must be an all-zero array of length 2*KMAX+2. */
double hodges_lehmann(const int *x, int n1, const int *y, int n2,
                      int *hx, int *hy, long *cnt) {
    int lox = x[0], hix = x[0], loy = y[0], hiy = y[0];
    for (int i = 0; i < n1; i++) { int v = x[i]; hx[v]++; if (v < lox) lox = v; if (v > hix) hix = v; }
    for (int i = 0; i < n2; i++) { int v = y[i]; hy[v]++; if (v < loy) loy = v; if (v > hiy) hiy = v; }
    int lod = lox - hiy + KMAX, hid = hix - loy + KMAX;
    for (int d = lod; d <= hid; d++) cnt[d] = 0;
    for (int a = lox; a <= hix; a++) {
        if (!hx[a]) continue;
        for (int b = loy; b <= hiy; b++) {
            if (!hy[b]) continue;
            cnt[a - b + KMAX] += (long)hx[a] * hy[b];
        }
    }
    long tot = (long)n1 * n2, k1 = (tot + 1) / 2, k2 = tot / 2 + 1, cum = 0;
    int v1 = -1, v2 = -1;
    for (int d = lod; d <= hid; d++) {
        if (!cnt[d]) continue;
        cum += cnt[d];
        if (v1 < 0 && cum >= k1) v1 = d;
        if (cum >= k2) { v2 = d; break; }
    }
    for (int i = 0; i < n1; i++) hx[x[i]] = 0;
    for (int i = 0; i < n2; i++) hy[y[i]] = 0;
    return 0.5 * ((v1 - KMAX) + (v2 - KMAX));
}

double hl_bootstrap(const int *x, int nx, const int *y, int ny,
                    int NB, RNG *r, int *hx, int *hy, long *cnt, int *bx, int *by) {
    double d = hodges_lehmann(x, nx, y, ny, hx, hy, cnt), ad = fabs(d);
    int above = 0;
    for (int b = 0; b < NB; b++) {
        for (int i = 0; i < nx; i++) bx[i] = x[rng_below(r, nx)];
        for (int i = 0; i < ny; i++) by[i] = y[rng_below(r, ny)];
        if (fabs(hodges_lehmann(bx, nx, by, ny, hx, hy, cnt) - d) >= ad) above++;
    }
    return (double)(above + 1) / (double)(NB + 1);
}

/* ---------- Mann-Whitney-Wilcoxon ---------- */
double mww_test(const int *x, int n1, const int *y, int n2, int *cx, int *cy) {
    int lo = 1 << 30, hi = 0, N = n1 + n2;
    for (int i = 0; i < n1; i++) { cx[x[i]]++; if (x[i] < lo) lo = x[i]; if (x[i] > hi) hi = x[i]; }
    for (int i = 0; i < n2; i++) { cy[y[i]]++; if (y[i] < lo) lo = y[i]; if (y[i] > hi) hi = y[i]; }
    double W = 0, tie = 0; int cum = 0;
    for (int v = lo; v <= hi; v++) {
        int c = cx[v] + cy[v]; if (!c) continue;
        double mr = cum + (c + 1) / 2.0;          /* midrank */
        W += cx[v] * mr; cum += c; tie += (double)c * c * c - c;
    }
    for (int i = 0; i < n1; i++) cx[x[i]] = 0;
    for (int i = 0; i < n2; i++) cy[y[i]] = 0;
    W -= (double)n1 * (n1 + 1) / 2.0;
    double z = W - (double)n1 * n2 / 2.0;
    double sigma = sqrt(((double)n1 * n2 / 12.0) * ((N + 1) - tie / ((double)N * (N - 1))));
    if (!(sigma > 0)) return 1.0;
    double corr = (z > 0) ? 0.5 : ((z < 0) ? -0.5 : 0.0);
    z = (z - corr) / sigma;
    double p = 2 * fmin(pnorm(z), 1 - pnorm(z));
    return p > 1 ? 1 : p;
}

/* ---------- Brunner-Munzel ---------- */
double bm_test(const int *x, int n1, const int *y, int n2, int *cx, int *cy) {
    int lo = 1 << 30, hi = 0;
    for (int i = 0; i < n1; i++) { cx[x[i]]++; if (x[i] < lo) lo = x[i]; if (x[i] > hi) hi = x[i]; }
    for (int i = 0; i < n2; i++) { cy[y[i]]++; if (y[i] < lo) lo = y[i]; if (y[i] > hi) hi = y[i]; }
    double m1 = 0, m2 = 0; int cum = 0;
    for (int v = lo; v <= hi; v++) {
        int c = cx[v] + cy[v]; if (!c) continue;
        double mr = cum + (c + 1) / 2.0;
        m1 += cx[v] * mr; m2 += cy[v] * mr; cum += c;
    }
    m1 /= n1; m2 /= n2;
    double v1 = 0, v2 = 0; int c1 = 0, c2 = 0; cum = 0;
    for (int v = lo; v <= hi; v++) {
        int c = cx[v] + cy[v]; if (!c) continue;
        double mr = cum + (c + 1) / 2.0; cum += c;
        if (cx[v]) { double rx = c1 + (cx[v] + 1) / 2.0, t = mr - rx - m1 + (n1 + 1) / 2.0;
                     v1 += cx[v] * t * t; c1 += cx[v]; }
        if (cy[v]) { double ry = c2 + (cy[v] + 1) / 2.0, t = mr - ry - m2 + (n2 + 1) / 2.0;
                     v2 += cy[v] * t * t; c2 += cy[v]; }
    }
    for (int i = 0; i < n1; i++) cx[x[i]] = 0;
    for (int i = 0; i < n2; i++) cy[y[i]] = 0;
    v1 /= (n1 - 1); v2 /= (n2 - 1);
    double den = n1 * v1 + n2 * v2;
    if (!(den > 0)) return 1.0;
    double stat = (double)n1 * n2 * (m2 - m1) / ((double)(n1 + n2) * sqrt(den));
    double df = den * den / ((n1 * v1) * (n1 * v1) / (n1 - 1) + (n2 * v2) * (n2 * v2) / (n2 - 1));
    return pt_two_sided(stat, df);
}

/* ---------- Mood's median test ---------- */
double mood_test(const int *x, int n1, const int *y, int n2, int *cx, int *cy) {
    int lo = 1 << 30, hi = 0, N = n1 + n2;
    for (int i = 0; i < n1; i++) { cx[x[i]]++; if (x[i] < lo) lo = x[i]; if (x[i] > hi) hi = x[i]; }
    for (int i = 0; i < n2; i++) { cy[y[i]]++; if (y[i] < lo) lo = y[i]; if (y[i] > hi) hi = y[i]; }
    int k1 = (N + 1) / 2, k2 = N / 2 + 1, cum = 0, v1 = -1, v2 = -1;
    for (int v = lo; v <= hi; v++) {
        int c = cx[v] + cy[v]; if (!c) continue;
        cum += c;
        if (v1 < 0 && cum >= k1) v1 = v;
        if (cum >= k2) { v2 = v; break; }
    }
    double M = 0.5 * (v1 + v2);
    long a1 = 0, a2 = 0;
    for (int v = lo; v <= hi; v++) if ((double)v > M) { a1 += cx[v]; a2 += cy[v]; }
    for (int i = 0; i < n1; i++) cx[x[i]] = 0;
    for (int i = 0; i < n2; i++) cy[y[i]] = 0;
    long b1 = n1 - a1, b2 = n2 - a2, ra = a1 + a2, rb = b1 + b2;
    if (ra == 0 || rb == 0) return 1.0;           /* degenerate table */
    double num = fabs((double)a1 * b2 - (double)a2 * b1) - 0.5 * N;  /* Yates */
    if (num < 0) num = 0;
    double chi = (double)N * num * num / ((double)ra * rb * n1 * n2);
    return erfc(sqrt(chi / 2.0));                 /* upper tail, 1 df */
}
