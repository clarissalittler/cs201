/* Keep both calls visible in the PLT, even for a literal default message. */
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
    const char *message = argc > 1 ? argv[1] : "Cedar to control";
    if (strlen(message) > 24) {
        puts("Message too long.");
        return 1;
    }
    puts(message);
    return 0;
}
