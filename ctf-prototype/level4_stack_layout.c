/* Lecture 7. Inspect the boundary without writing past it. */
#include <stdio.h>
#include <string.h>

struct label {
    char name[12];
    unsigned int route;
};

static void display(const struct label *item, void *frame) {
    printf("frame %p\nname  %p\nroute %p\n", frame,
           (void *)item->name, (void *)&item->route);
    printf("Route %u carries [%s].\n", item->route, item->name);
}

static int pack(const char *name) {
    struct label item = {.route = 201};
    size_t length = strlen(name);
    if (length >= sizeof item.name) {
        puts("Label too long. No bytes copied.");
        return 1;
    }
    memcpy(item.name, name, length + 1);
    display(&item, __builtin_frame_address(0));
    return 0;
}

int main(int argc, char **argv) {
    return pack(argc > 1 ? argv[1] : "Cedar");
}
