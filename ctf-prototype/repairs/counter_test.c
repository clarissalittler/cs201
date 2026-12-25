/* A reproducible interleaving with no unsynchronized accesses to total. */
#define _POSIX_C_SOURCE 200809L
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "counter.h"

static pthread_mutex_t mutex = PTHREAD_MUTEX_INITIALIZER;
static pthread_barrier_t released;
static long total;
static _Thread_local int held, releases, reads, writes;

static void require(int condition, const char *message) {
    if (!condition) {
        fprintf(stderr, "%s\n", message);
        exit(1);
    }
}

static void check(int rc) {
    if (rc) {
        fprintf(stderr, "pthread error: %s\n", strerror(rc));
        exit(2);
    }
}

void lock_total(void) {
    require(!held, "This worker already holds the mutex.");
    check(pthread_mutex_lock(&mutex));
    held = 1;
}

void unlock_total(void) {
    require(held, "This worker cannot release a mutex it does not hold.");
    held = 0;
    check(pthread_mutex_unlock(&mutex));
    /* The first worker to release waits until both have released once.
       Crucially, neither waits while holding the mutex. */
    if (++releases == 1) {
        int rc = pthread_barrier_wait(&released);
        if (rc != PTHREAD_BARRIER_SERIAL_THREAD)
            check(rc);
    }
}

long read_total(void) {
    require(held, "Read the total while holding its mutex.");
    ++reads;
    return total;
}

void write_total(long value) {
    require(held, "Write the total while holding its mutex.");
    ++writes;
    total = value;
}

static void *worker(void *arg) {
    credit(*(long *)arg);
    require(!held, "A worker returned with the mutex still locked.");
    require(reads == 1 && writes == 1, "Each delivery requires one read and one write.");
    return NULL;
}

int main(void) {
    long cases[][3] = {{10, 3, 7}, {0, 1, 1}, {41, 9, 2}};
    int failed = 0;
    check(pthread_barrier_init(&released, NULL, 2));
    for (size_t i = 0; i < sizeof cases / sizeof cases[0]; ++i) {
        pthread_t workers[2];
        total = cases[i][0];
        long expected = total + cases[i][1] + cases[i][2];
        for (int n = 0; n < 2; ++n)
            check(pthread_create(&workers[n], NULL, worker, &cases[i][n + 1]));
        for (int n = 0; n < 2; ++n)
            check(pthread_join(workers[n], NULL));
        printf("start %ld, deliveries %ld and %ld | expected %ld, got %ld\n",
               cases[i][0], cases[i][1], cases[i][2], expected, total);
        failed |= total != expected;
    }
    check(pthread_barrier_destroy(&released));
    check(pthread_mutex_destroy(&mutex));
    if (failed)
        return 1;
    puts("All station tests passed.");
    return 0;
}
