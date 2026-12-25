#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "transmit.h"

struct scenario {
    const char *name;
    size_t length;
    int steps[8];  /* positive counts, zero progress or negative errno */
    int expected;
    size_t delivered;
};
static const struct scenario *plan;
static unsigned char report[100], received[100];
static size_t used, step;
static int stopped;

ssize_t station_send(const unsigned char *data, size_t count) {
    if (stopped || used >= plan->length || step >= 8) {
        fprintf(stderr, "%s | %s. No further call is needed.\n", plan->name,
                stopped ? "The previous call failed or made zero progress" :
                plan->length == 0 ? "The block starts empty" : "The block is complete");
        exit(1);
    }
    if (count != plan->length - used) {
        fprintf(stderr, "%s | after %zu bytes, expected a request for %zu, got %zu\n",
                plan->name, used, plan->length - used, count);
        exit(1);
    }
    if (data != report + used) {
        fprintf(stderr, "%s | next unsent offset is %zu\n", plan->name, used);
        exit(1);
    }
    int action = plan->steps[step++];
    stopped = action <= 0 && action != -EINTR;
    if (action < 0) {
        errno = -action;
        return -1;
    }
    size_t n = (size_t)action < count ? (size_t)action : count;
    memcpy(received + used, data, n);
    used += n;
    return (ssize_t)n;
}

int main(void) {
    /* Keep earlier results in order if a later request stops the run. */
    setvbuf(stdout, NULL, _IONBF, 0);
    const struct scenario cases[] = {
        {"03:17 report", 100, {37, 63}, 0, 100},
        {"interrupted twice", 12, {-EINTR, 3, -EINTR, 2, 7}, 0, 12},
        {"one byte at a time", 5, {1, 1, 1, 1, 1}, 0, 5},
        {"peer gone", 9, {4, -EPIPE}, -1, 4},
        {"no progress", 5, {2, 0}, -1, 2},
        {"empty block", 0, {0}, 0, 0}
    };
    for (size_t i = 0; i < sizeof report; ++i)
        report[i] = (unsigned char)i;  /* includes a NUL */
    int failed = 0;
    for (size_t i = 0; i < sizeof cases / sizeof cases[0]; ++i) {
        plan = &cases[i];
        used = step = stopped = 0;
        int result = transmit(report, plan->length);
        if (result == plan->expected && used == plan->delivered &&
            (plan->expected == 0 || stopped) &&
            !memcmp(received, report, used)) {
            printf("%s | passed\n", plan->name);
            continue;
        }
        failed = 1;
        if (plan->expected == -1 && !stopped && used == plan->delivered) {
            printf("%s | only %zu of %zu bytes sent. Try the remaining bytes to observe the failure.\n",
                   plan->name, used, plan->length);
            continue;
        }
        printf("%s | expected %zu bytes and status %d, got %zu and %d\n",
               plan->name, plan->delivered, plan->expected, used, result);
        if (step && plan->steps[step - 1] == -EINTR)
            puts("  Interrupted. How many bytes did this call accept?");
        else if (used < plan->length && !stopped)
            printf("  %zu bytes remain. Where should the next call start?\n", plan->length - used);
        else if (stopped)
            puts("  An earlier success cannot complete a failed report.");
    }
    if (failed)
        return 1;
    puts("All station tests passed.");
}
