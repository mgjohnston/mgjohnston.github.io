/* validate.c -- reads test cases on stdin, prints "mww bm mood" per case.
   Case format:  n1 n2 \n x1..xn1 \n y1..yn2
   Driven by check_tests.py, which compares against scipy. */
#include "tests.h"

int main(void) {
    int *cx = calloc(KMAX, sizeof *cx), *cy = calloc(KMAX, sizeof *cy);
    int n1, n2;
    while (scanf("%d %d", &n1, &n2) == 2) {
        int *x = malloc(n1 * sizeof *x), *y = malloc(n2 * sizeof *y);
        for (int i = 0; i < n1; i++) if (scanf("%d", &x[i]) != 1) return 1;
        for (int i = 0; i < n2; i++) if (scanf("%d", &y[i]) != 1) return 1;
        printf("%.12g %.12g %.12g\n", mww_test(x, n1, y, n2, cx, cy),
                                      bm_test (x, n1, y, n2, cx, cy),
                                      mood_test(x, n1, y, n2, cx, cy));
        free(x); free(y);
    }
    return 0;
}
