/* Lecture 14/18. Match addresses to mappings from this same process. */
#define _POSIX_C_SOURCE 200809L
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static const char station[] = "Cedar";
static int route = 201;
static char backlog[16384];

int main(void) {
    int ticket = route;
    uintptr_t samples[] = {
        (uintptr_t)&main, (uintptr_t)station, (uintptr_t)&route,
        (uintptr_t)&backlog[sizeof backlog - 1], (uintptr_t)&ticket
    };
    const char *names[] = {".text", ".rodata", ".data", ".bss", "stack"};
    size_t count = sizeof samples / sizeof samples[0];

    FILE *maps = fopen("/proc/self/maps", "r");
    if (!maps) {
        perror("/proc/self/maps");
        return 1;
    }
    for (size_t i = 0; i < count; ++i) {
        printf("%-8s 0x%" PRIxPTR "\n", names[i], samples[i]);
    }
    puts("\nMatching rows from /proc/self/maps");
    char *line = NULL;
    size_t capacity = 0;
    while (getline(&line, &capacity, maps) != -1) {
        uintptr_t start, end;
        if (sscanf(line, "%" SCNxPTR "-%" SCNxPTR, &start, &end) != 2) {
            continue;
        }
        for (size_t i = 0; i < count; ++i) {
            if (start <= samples[i] && samples[i] < end) {
                fputs(line, stdout);
                break;
            }
        }
    }
    int failed = !feof(maps);
    if (failed) {
        perror("reading /proc/self/maps");
    }
    free(line);
    fclose(maps);
    return failed;
}
