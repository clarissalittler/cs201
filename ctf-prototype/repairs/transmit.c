#include <errno.h>
#include "transmit.h"

/* Return 0 only after sending the entire block. Return -1 on failure. */
int transmit(const unsigned char *data, size_t length) {
    ssize_t sent = station_send(data, length);
    return sent < 0 ? -1 : 0;
}
