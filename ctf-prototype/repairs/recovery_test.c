/* One small report, one relay and an independent control channel.
   The control channel keeps the auditor alive while the relay checks EOF. */
#include <fcntl.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <unistd.h>

void setup_relay(int, int);
void setup_probe(int, int);
void setup_auditor(int, int, int);

static void require(int condition, const char *what) {
    if (!condition) {
        fprintf(stderr, "Stopped at %s\n", what);
        exit(1);
    }
}

static int live(int fd) {
    return fcntl(fd, F_GETFD) != -1;
}

static int success(pid_t pid) {
    int status;
    return waitpid(pid, &status, 0) == pid && WIFEXITED(status) && WEXITSTATUS(status) == 0;
}

static int trial(int spare) {
    int report[2], control[2];
    int extra = spare ? dup(STDOUT_FILENO) : -1;
    require(pipe(report) == 0 && socketpair(AF_UNIX, SOCK_STREAM, 0, control) == 0, "startup");
    int r = report[0], w = report[1];
    fflush(stdout);
    pid_t probe = fork();
    require(probe >= 0, "fork probe");
    if (probe == 0) {
        close(control[0]);
        close(control[1]);
        setup_probe(r, w);
        int ok = !live(r) && write(w, "41", 2) == 2;
        close(w);
        _exit(ok ? 0 : 1);
    }
    pid_t audit = fork();
    require(audit >= 0, "fork auditor");
    if (audit == 0) {
        close(control[0]);
        int alias = dup(w);
        require(alias >= 0, "dup");
        printf("auditor inherited read=%d write=%d, dup(%d)=%d\n", r, w, w, alias);
        setup_auditor(r, w, alias);
        printf("auditor still open after setup:");
        if (live(r)) printf(" %d", r);
        if (live(w)) printf(" %d", w);
        if (live(alias)) printf(" %d", alias);
        puts("");
        fflush(stdout);
        char ack;
        int clean = !live(r) && !live(w) && !live(alias);
        require(write(control[1], "R", 1) == 1, "auditor ready");
        require(read(control[1], &ack, 1) == 1, "await relay status");
        close(control[1]);
        _exit(clean ? 0 : 1);
    }

    close(control[1]);
    setup_relay(r, w);
    char ready;
    require(read(control[0], &ready, 1) == 1, "relay start");
    require(success(probe), "probe write and exit");
    char data[2];
    require(read(r, data, 2) == 2 && data[0] == '4' && data[1] == '1', "read report 41");
    /* A pending EOF is readable immediately. Do not actually hang the lab. */
    struct pollfd p = {r, POLLIN, 0};
    int eof = poll(&p, 1, 0) > 0 && read(r, data, 1) == 0;
    printf("relay got 41, probe exited | next read: %s\n", eof ? "EOF" : "would block");
    require(write(control[0], "X", 1) == 1, "release auditor");
    int clean = success(audit) && !live(w);
    close(control[0]);
    close(r);
    if (live(w)) close(w);
    if (extra >= 0) close(extra);
    return clean && eof;
}

int main(void) {
    int first = trial(0);
    int second = trial(1);
    if (!first || !second)
        return 1;
    puts("All station tests passed.");
}
