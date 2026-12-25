#include "stream.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static struct stream clients[2];
static char events[512];
static int failed;

/* Start each example with fresh slots so one mistake doesn't spoil the next. */
static void start_example(void) {
    memset(clients, 0, sizeof clients);
    events[0] = '\0';
}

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
    puts("1. Lines | A[] means an empty line. Silence means no emit call.");
    start_example();
    receive(0, "IN");
    expect("unfinished IN", "");
    receive(0, "FO\n");
    expect("finish with FO and newline", "A[INFO]");

    start_example();
    receive(0, "ONE\nTWO\n\nTHREE\n");
    expect("several lines", "A[ONE]A[TWO]A[]A[THREE]");
    start_example();
    const char *text = "GO\nUP\n";
    for (size_t i = 0; i < strlen(text); ++i)
        feed(clients, text + i, 1);
    expect("one byte per read", "A[GO]A[UP]");
    if (failed)
        return 1;

    puts("2. Clients | Check each receive against the wire trace.");
    start_example();
    receive(0, "RECO");
    expect("row 1", "");
    receive(1, "GET TEMP\n");
    expect("row 2", "B[GET TEMP]");
    receive(0, "UNT 41\nPI");
    expect("row 3", "A[RECOUNT 41]");
    receive(1, "QUIT\n");
    expect("row 4", "B[QUIT]");
    receive(0, "NG\n");
    expect("row 5", "A[PING]");

    start_example();
    receive(0, "OLD");
    receive(1, "ST");
    disconnect(clients);
    receive(0, "NEW\n");
    receive(1, "ILL\n");
    expect("slot reuse", "A[NEW]B[STILL]");
    if (failed)
        return 1;

    puts("3. Limits | Count payload bytes separately from the newline.");
    start_example();
    receive(0, "0123456789abcdef");
    expect("16 before newline", "");
    receive(0, "\n");
    expect("exactly 16", "A[0123456789abcdef]");
    start_example();
    receive(0, "0123456789abcdefX");
    expect("overlong before newline", "");
    receive(0, "TAIL\nOK\n");
    expect("overlong, then valid", "A[OK]");
    start_example();
    receive(0, "0123456789abcdefX");
    disconnect(clients);
    receive(0, "FRESH\n");
    expect("disconnect during discard", "A[FRESH]");
    if (failed)
        return 1;
    puts("All station tests passed.");
}
