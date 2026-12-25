#include "stream.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static struct stream clients[2];
static char events[512];
static int failed;

void emit(struct stream *client, const char *line) {
    if (client != clients && client != clients + 1) {
        puts("Unknown client.");
        exit(1);
    }
    size_t used = strlen(events);
    int n = snprintf(events + used, sizeof events - used, "%c[%.*s]",
                     client == clients ? 'A' : 'B', LIMIT + 1, line);
    if (n < 0 || (size_t)n >= sizeof events - used)
        exit(1);
}

static void expect(const char *name, const char *wanted) {
    if (strcmp(events, wanted)) {
        printf("%s | expected %s, got %s\n", name, *wanted ? wanted : "silence",
               *events ? events : "silence");
        failed = 1;
    }
    events[0] = '\0';
}

static void receive(int id, const char *bytes) {
    feed(&clients[id], bytes, strlen(bytes));
}

int main(void) {
    receive(0, "RECO");
    expect("unfinished A", "");
    receive(1, "GET TEMP\n");
    receive(0, "UNT 41\nPI");
    receive(1, "QUIT\n");
    receive(0, "NG\n");
    expect("interleaved clients", "B[GET TEMP]A[RECOUNT 41]B[QUIT]A[PING]");

    receive(0, "ONE\nTWO\n\nTHREE\n");
    expect("several lines", "A[ONE]A[TWO]A[]A[THREE]");
    const char *text = "RECOUNT 41\nPING\n";
    for (size_t i = 0; i < strlen(text); ++i)
        feed(clients, text + i, 1);
    expect("one byte per read", "A[RECOUNT 41]A[PING]");

    receive(0, "OLD");
    receive(1, "ST");
    disconnect(clients);
    receive(0, "NEW\n");
    receive(1, "ILL\n");
    expect("slot reuse", "A[NEW]B[STILL]");

    receive(0, "0123456789abcdef\n");
    expect("exactly 16", "A[0123456789abcdef]");
    receive(0, "0123456789abcdefX");
    receive(0, "TAIL\nOK\n");
    expect("overlong, then valid", "A[OK]");
    receive(0, "0123456789abcdefX");
    disconnect(clients);
    receive(0, "FRESH\n");
    expect("disconnect during discard", "A[FRESH]");
    if (failed)
        return 1;
    puts("All station tests passed.");
}
