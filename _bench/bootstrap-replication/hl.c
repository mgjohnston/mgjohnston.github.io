/* hl.c -- does a smoother location statistic fix the bootstrap's conservatism?
   Compares the published median bootstrap with the same centred bootstrap
   driven by a Hodges-Lehmann estimator.
   Usage: ./hl [nsim] [nboot]   (defaults 1500 1000) */
#include "tests.h"
#ifdef _OPENMP
#include <omp.h>
#endif

int main(int argc, char **argv) {
    int NSIM  = (argc > 1) ? atoi(argv[1]) : 1500;
    int NBOOT = (argc > 2) ? atoi(argv[2]) : 1000;
    Dists D; dists_load(&D, "dists.txt");

    const char *sc[][3] = {
        {"A  type I: identical (mock vs mock)",   "mock",    "mock"},
        {"P  power: Diao counts, medians 5 vs 8", "diaoCol", "diaoFh2"},
    };
    int nvals[] = {20, 30, 50, 100}, NN = 4;

    FILE *csv = fopen("results_hl.csv", "w");
    fprintf(csv, "scenario,n,nsim,nboot,median_boot_pct,hl_boot_pct\n");
    printf("nsim=%d  nboot=%d  alpha=0.05\n\n", NSIM, NBOOT);
    printf("%-42s %5s %14s %10s\n", "scenario", "n", "median boot", "HL boot");

    for (int s = 0; s < 2; s++) {
        int ia = dists_find(&D, sc[s][1]), ib = dists_find(&D, sc[s][2]);
        for (int q = 0; q < NN; q++) {
            int n = nvals[q]; long rmed = 0, rhl = 0;
            #pragma omp parallel reduction(+:rmed,rhl)
            {
                int tid = 0;
                #ifdef _OPENMP
                tid = omp_get_thread_num();
                #endif
                RNG r; rng_seed(&r, 0xABCDULL * (s * 10 + q) + 31337 + (uint64_t)tid * 1000003ULL);
                int *h  = calloc(KMAX, sizeof *h);
                int *hx = calloc(KMAX, sizeof *hx), *hy = calloc(KMAX, sizeof *hy);
                long *cnt = calloc(2 * KMAX + 2, sizeof *cnt);
                int *X = malloc(n * sizeof *X), *Y = malloc(n * sizeof *Y);
                int *bx = malloc(n * sizeof *bx), *by = malloc(n * sizeof *by);
                #pragma omp for
                for (int it = 0; it < NSIM; it++) {
                    dists_draw(D.cdf[ia], X, n, &r);
                    dists_draw(D.cdf[ib], Y, n, &r);
                    if (median_bootstrap(X, n, Y, n, NBOOT, &r, h, bx, by)        < 0.05) rmed++;
                    if (hl_bootstrap(X, n, Y, n, NBOOT, &r, hx, hy, cnt, bx, by)  < 0.05) rhl++;
                }
                free(h); free(hx); free(hy); free(cnt); free(X); free(Y); free(bx); free(by);
            }
            printf("%-42s %5d %14.2f %10.2f\n", q ? "" : sc[s][0], n,
                   100.0 * rmed / NSIM, 100.0 * rhl / NSIM);
            fprintf(csv, "\"%s\",%d,%d,%d,%.4f,%.4f\n", sc[s][0], n, NSIM, NBOOT,
                    100.0 * rmed / NSIM, 100.0 * rhl / NSIM);
        }
        printf("\n");
    }
    fclose(csv);
    return 0;
}
