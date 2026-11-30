// Sum the integers in a file, the C way: sentinels, errno, and checks that are
// easy to forget. Pair with src/bin/05_result.rs.
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Returns 0 on success, -1 on error (and errno or *bad_line says why).
int sum_file(const char *path, long *out, int *bad_line) {
    FILE *f = fopen(path, "r");
    if (f == NULL) return -1;                    // errno set by fopen

    char line[256];
    long total = 0;
    int lineno = 0;
    while (fgets(line, sizeof line, f) != NULL) {
        lineno++;
        line[strcspn(line, "\n")] = '\0';
        if (line[0] == '\0') continue;
        char *end;
        errno = 0;                               // strtol only sets errno on overflow
        long n = strtol(line, &end, 10);
        if (errno != 0 || *end != '\0') {        // forget either check: silent garbage
            *bad_line = lineno;
            fclose(f);
            errno = EINVAL;
            return -1;
        }
        total += n;
    }
    fclose(f);
    *out = total;
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 2) { fprintf(stderr, "usage: %s FILE\n", argv[0]); return 2; }
    long total;
    int bad_line = 0;
    if (sum_file(argv[1], &total, &bad_line) != 0) {
        if (bad_line) fprintf(stderr, "line %d: not an integer\n", bad_line);
        else          fprintf(stderr, "%s: %s\n", argv[1], strerror(errno));
        return 1;
    }
    printf("total = %ld\n", total);
    return 0;
}
