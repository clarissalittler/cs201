#include <stddef.h>
#include <stdbool.h>

enum { LIMIT = 16 };
struct stream {
    char pending[LIMIT + 1];
    size_t used;
    bool discard;
};

/* The station copies a complete line immediately, without the newline. */
void emit(struct stream *client, const char *line);
void feed(struct stream *client, const char *chunk, size_t length);
void disconnect(struct stream *client);
