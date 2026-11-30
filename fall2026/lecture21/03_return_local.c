// Returning the address of a stack slot. It compiles without a warning.
// Pair with broken/b3_return_local.rs. Draw the stack frame from the
// assembly unit: after `ret` the slot is below %rsp and the next call reuses it.
#include <stdio.h>

// gcc quietly turns a direct `return &answer;` into `return NULL;`, which hides
// the bug. Laundering the address through a function keeps the real pointer.
__attribute__((noinline)) int *launder(int *p) { return p; }

int *make_answer(void) {
    int answer = 42;
    return launder(&answer);    // pointer into a frame that is about to die
}

// Same shape of frame as make_answer: its local lands in the same slot.
__attribute__((noinline)) int clobber(void) {
    int other = -1;
    launder(&other);        // taking the address gives it the same frame layout
    return other;
}

int main(void) {
    int *p = make_answer();
    clobber();              // reuse the same stack region
    printf("*p = %d (expected 42)\n", *p);
    return 0;
}
