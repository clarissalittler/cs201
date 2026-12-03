#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// this is a tiny example of how unrestricted assignment of addresses to pointers can cause
// problems like freeing the same memory twice
// it's a tiny, artificial, example but it works regardless.

int main(void) {
    char* s1 = malloc(6);
    strcpy(s1, "hello");
    char* s2 = s1;          // both variables point at the same buffer 
    printf("%s %s\n", s1, s2);
    free(s1);
    free(s2);               // double free: undefined behavior
    return 0;
}
