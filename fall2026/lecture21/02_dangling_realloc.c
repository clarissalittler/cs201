// A pointer into a growable array survives a realloc that moved the buffer.
// Compiles clean; reads freed memory. Pair with src/bin/02_borrow.rs and
// broken/b2_push_while_borrowed.rs.
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    size_t cap = 1, len = 1;
    int *v = malloc(cap * sizeof *v);
    v[0] = 1;
    void *neighbor = malloc(64);      // sits right after v, so v can't grow in place
    int *first = &v[0];               // borrow an element

    for (int i = 2; i <= 1000; i++) { // "push" until realloc moves the block
        if (len == cap) {
            cap *= 2;
            v = realloc(v, cap * sizeof *v);
        }
        v[len++] = i;
    }
    printf("v[0] = %d, *first = %d  (first=%p, v=%p)\n",
           v[0], *first, (void *)first, (void *)v);   // use after free
    free(v);
    free(neighbor);
    return 0;
}
