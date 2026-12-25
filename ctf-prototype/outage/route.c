/* Compare actual elapsed times separately from the tiny cache on paper. */
#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <time.h>

enum { SIDE = 1024 };
static unsigned grid[SIDE][SIDE];

static uint64_t scan(int columns) {
    uint64_t sum = 0;
    for (int i = 0; i < SIDE; ++i)
        for (int j = 0; j < SIDE; ++j)
            sum += columns ? grid[j][i] : grid[i][j];
    return sum;
}

int main(void) {
    uint64_t expected = 0;
    for (int i = 0; i < SIDE; ++i)
        for (int j = 0; j < SIDE; ++j) {
            grid[i][j] = (i * SIDE + j) % 251;
            expected += grid[i][j];
        }
    for (int trial = 0; trial < 4; ++trial) {
        for (int pass = 0; pass < 2; ++pass) {
            int columns = (trial + pass) % 2;
            struct timespec a, b;
            if (clock_gettime(CLOCK_MONOTONIC, &a)) return 1;
            uint64_t sum = scan(columns);
            if (clock_gettime(CLOCK_MONOTONIC, &b)) return 1;
            double ms = 1000.0 * (b.tv_sec - a.tv_sec) + (b.tv_nsec - a.tv_nsec) / 1e6;
            printf("trial %d  %-7s  sum %lu  %.3f ms\n",
                   trial + 1, columns ? "columns" : "rows", (unsigned long)sum, ms);
            if (sum != expected) return 1;
        }
    }
}
