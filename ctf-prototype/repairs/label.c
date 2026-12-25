#include <stdlib.h>
#include <string.h>
#include "label.h"

/* The caller owns the returned label, including its private copy of name. */
struct label *make_label(const char *name) {
    struct label *item = malloc(sizeof *item);
    if (!item)
        return NULL;
    item->name = malloc(strlen(name) + 1);
    if (!item->name) {
        return NULL;
    }
    strcpy(item->name, name);
    return item;
}

/* Passing NULL is allowed. */
void drop_label(struct label *item) {
    if (item) {
        free(item);
    }
}
