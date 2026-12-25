/* Reproduce the station's Linux/glibc transcript. No second alarm call. */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

int main(int argc, char **argv) {
    /* Without arguments, use the normal stdout buffering for this device. */
    if (argc > 1) {
        int mode = strcmp(argv[1], "line") == 0 ? _IOLBF : _IOFBF;
        if (setvbuf(stdout, NULL, mode, BUFSIZ) != 0)
            return 1;
    }
    printf("03:17:02 ALARM 41\n");
    if (argc > 1 && strcmp(argv[1], "flush") == 0 && fflush(stdout) != 0)
        return 1;
    pid_t child = fork();
    if (child < 0) {
        perror("fork");
        return 1;
    }
    if (child == 0) {
        puts("child: snapshot complete");
        return 0;
    }
    int status;
    if (waitpid(child, &status, 0) != child || !WIFEXITED(status) || WEXITSTATUS(status))
        return 1;
    puts("parent: snapshot archived");
    return 0;
}
