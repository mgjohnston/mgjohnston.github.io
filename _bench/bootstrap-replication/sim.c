/* sim.c -- type I error and power of four two-sample tests on count data.
   Usage: ./sim [nsim] [nboot]   (defaults 4000 1000)
   Writes a table to stdout and results.csv to disk. */
#include "tests.h"
#ifdef _OPENMP
#include <omp.h>
#endif

typedef struct { const char *label; const char *a; const char *b; int h0_true; } Scenario;

int main(int argc, char **argv) {
    int NSIM  = (argc > 1) ? atoi(argv[1]) : 4000;
    int NBOOT = (argc > 2) ? atoi(argv[2]) : 1000;

    Dists D; dists_load(&D, "dists.txt");

    /* In A-D the two populations have equal medians, so every rejection is a
       type I error for the null "medians are equal". P has a true median shift. */
    Scenario sc[] = {
        {"A identical (mock vs mock)",                   "mock",     "mock",       1},
        {"B median-matched real shapes (mock/chitin+4)", "mock",     "chit_shift", 1},
        {"C median-matched var 10 vs 50 (Pois vs NB)",   "pois10",   "nb50",       1},
        {"D layer counts, medians tied (Col-0/atfh2)",   "layerCol", "layerFh2",   1},
        {"P POWER: Diao counts, true medians 5 vs 8",    "diaoCol",  "diaoFh2",    0},
    };
    int NS = (int)(sizeof sc / sizeof sc[0]);
    int nvals[] = {10, 15, 20, 30, 50, 100};
    int NN = (int)(sizeof nvals / sizeof nvals[0]);

    FILE *csv = fopen("results.csv", "w");
    fprintf(csv, "scenario,h0_true,n,nsim,nboot,boot_pct,mood_pct,mww_pct,bm_pct,"
                 "tied_median_pct,p_exactly_1_pct\n");

    printf("nsim=%d  nboot=%d  alpha=0.05\n", NSIM, NBOOT);
    printf("A-D: H0 true (equal medians) -> entries are type I error %%\n");
    printf("P  : H0 false                -> entries are power %%\n\n");
    printf("%-47s %5s %7s %7s %7s %7s %7s %7s\n",
           "scenario", "n", "boot", "Mood", "MWW", "BM", "tied", "p==1");

    for (int s = 0; s < NS; s++) {
        int ia = dists_find(&D, sc[s].a), ib = dists_find(&D, sc[s].b);
        for (int q = 0; q < NN; q++) {
            int n = nvals[q];
            long rboot = 0, rmood = 0, rmww = 0, rbm = 0, tied = 0, pone = 0;

            #pragma omp parallel reduction(+:rboot,rmood,rmww,rbm,tied,pone)
            {
                int tid = 0;
                #ifdef _OPENMP
                tid = omp_get_thread_num();
                #endif
                RNG r;
                /* seed depends only on (scenario, n, thread) -> reproducible for a
                   fixed thread count; set OMP_NUM_THREADS=1 for a strict rerun. */
                rng_seed(&r, 0x9E37ULL * (s * 100 + q) + 7777 + (uint64_t)tid * 1000003ULL);
                int *h  = calloc(KMAX, sizeof *h);
                int *cx = calloc(KMAX, sizeof *cx);
                int *cy = calloc(KMAX, sizeof *cy);
                int *X  = malloc(n * sizeof *X),  *Y  = malloc(n * sizeof *Y);
                int *bx = malloc(n * sizeof *bx), *by = malloc(n * sizeof *by);

                #pragma omp for
                for (int it = 0; it < NSIM; it++) {
                    dists_draw(D.cdf[ia], X, n, &r);
                    dists_draw(D.cdf[ib], Y, n, &r);

                    double d = median_int(X, n, h) - median_int(Y, n, h);
                    if (d == 0.0) tied++;

                    double pb = median_bootstrap(X, n, Y, n, NBOOT, &r, h, bx, by);
                    if (pb >= 1.0)  pone++;
                    if (pb   < 0.05) rboot++;
                    if (mood_test(X, n, Y, n, cx, cy) < 0.05) rmood++;
                    if (mww_test (X, n, Y, n, cx, cy) < 0.05) rmww++;
                    if (bm_test  (X, n, Y, n, cx, cy) < 0.05) rbm++;
                }
                free(h); free(cx); free(cy); free(X); free(Y); free(bx); free(by);
            }

            double pb = 100.0*rboot/NSIM, pm = 100.0*rmood/NSIM,
                   pw = 100.0*rmww/NSIM,  pbm = 100.0*rbm/NSIM,
                   pt = 100.0*tied/NSIM,  p1 = 100.0*pone/NSIM;
            printf("%-47s %5d %7.2f %7.2f %7.2f %7.2f %7.1f %7.1f\n",
                   q ? "" : sc[s].label, n, pb, pm, pw, pbm, pt, p1);
            fprintf(csv, "\"%s\",%d,%d,%d,%d,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f\n",
                    sc[s].label, sc[s].h0_true, n, NSIM, NBOOT, pb, pm, pw, pbm, pt, p1);
        }
        printf("\n");
    }
    fclose(csv);
    fprintf(stderr, "wrote results.csv\n");
    return 0;
}
