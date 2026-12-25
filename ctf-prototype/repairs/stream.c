#include "stream.h"

/* One call per receive. The driver supplies one zeroed stream per client. */
void feed(struct stream *client, const char *chunk, size_t length) {
    for (size_t i = 0; i < length; ++i) {
        if (chunk[i] == '\n') {
            client->pending[client->used] = '\0';
            emit(client, client->pending);
            client->used = 0;
            return;
        }
        if (client->used < LIMIT)
            client->pending[client->used++] = chunk[i];
    }
    if (client->used) {
        client->pending[client->used] = '\0';
        emit(client, client->pending);
        client->used = 0;
    }
}

void disconnect(struct stream *client) {
    (void)client;
}
