/* Shared driver for levels 2 and 3. SysV returns this pair in %rax and %rdx. */
#include <stdio.h>
#include <string.h>

struct pair {
    long first;
    long second;
};

extern struct pair puzzle(void);

int main(int argc, char **argv) {
    struct pair answer = puzzle();
    if (argc != 3) {
        puts("Trace puzzle in GDB. Submit both observations with check.py.");
        return 64;
    }
    char first[32], second[32];
    snprintf(first, sizeof first, "%ld", answer.first);
    snprintf(second, sizeof second, "%ld", answer.second);
    /* One bit per mismatch so the checker can point to the relevant step. */
    int wrong_first = strcmp(first, argv[1]) != 0;
    int wrong_second = strcmp(second, argv[2]) != 0;
    return wrong_first | (wrong_second << 1);
}
