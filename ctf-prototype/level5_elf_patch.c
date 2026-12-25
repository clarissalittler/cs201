/* Lecture 18. Find the decision in the stripped file. Leave the file intact. */
#include <stdio.h>

int main(int argc, char **argv) {
    if (argc == 3) {
        puts(argv[2]);
    } else {
        puts("The station expects two arguments.");
    }
    return 0;
}
