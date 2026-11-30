// Two owners of one heap block. Compiles clean; frees it twice.
// Pair with lecture1 src/bin/01_move.rs.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    char *s1 = malloc(6);
    strcpy(s1, "hello");
    char *s2 = s1;          // "copy" the pointer: now two owners
    printf("%s %s\n", s1, s2);
    free(s1);
    free(s2);               // double free: undefined behavior
    return 0;
}
