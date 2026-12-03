#include <stdio.h>

int* make_answer(int n) {
    int answer = n;
    int *p = &answer;    // going through a variable stops gcc from swapping in NULL
    return p;
}

int main(void) {
    int *p = make_answer(42);
    make_answer(-1);     // same function/frame structure so we can clobber a value by returning a pointer to a stack value
    printf("*p = %d (expected 42)\n", *p);
    return 0;
}
