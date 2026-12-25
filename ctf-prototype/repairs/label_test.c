/* GNU ld redirects the exercise's malloc and free calls here. Keep released
   blocks until the case ends so a second release can be diagnosed. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "label.h"

void *__real_malloc(size_t size);
void __real_free(void *ptr);
static void *blocks[2];
static int live[2], attempts, fail_at;

static void require(int condition, const char *message) {
    if (!condition) {
        fprintf(stderr, "%s\n", message);
        exit(1);
    }
}

void *__wrap_malloc(size_t size) {
    require(attempts < 2, "Keep the two original allocations.");
    int slot = attempts++;
    if (attempts == fail_at)
        return NULL;
    blocks[slot] = __real_malloc(size);
    require(blocks[slot] != NULL, "The test machine ran out of memory.");
    live[slot] = 1;
    return blocks[slot];
}

void __wrap_free(void *ptr) {
    if (!ptr)
        return;
    int slot = ptr == blocks[0] ? 0 : ptr == blocks[1] ? 1 : -1;
    require(slot >= 0, "Release only memory allocated by make_label.");
    require(live[slot], "A block was released twice.");
    require(slot != 1 || live[0], "The label holding the name pointer was already released.");
    live[slot] = 0;
}

static int exercise(int failure) {
    char source[] = "Alder";
    fail_at = failure;
    attempts = 0;
    struct label *item = make_label(source);
    if (failure) {
        require(attempts == failure && !item, "Return NULL on allocation failure.");
    } else {
        require(attempts == 2 && live[0] && live[1] && item == blocks[0]
                && item->name == blocks[1], "Return a live label with its own allocated name.");
        source[0] = 'X';
        require(strcmp(item->name, "Alder") == 0, "The label must keep a copy of the original name.");
        drop_label(item);
    }
    drop_label(NULL);
    int leaks = live[0] + live[1];
    printf("%s | expected 0 live blocks, got %d%s%s\n",
           failure == 1 ? "first allocation fails" :
           failure == 2 ? "second allocation fails" : "create and drop",
           leaks, live[0] ? " (label)" : "", live[1] ? " (name)" : "");
    for (int i = 0; i < 2; ++i) {
        __real_free(blocks[i]);
        blocks[i] = NULL;
        live[i] = 0;
    }
    return leaks;
}

int main(void) {
    int leaks = exercise(0);
    leaks += exercise(1);
    leaks += exercise(2);
    if (leaks)
        return 1;
    puts("All station tests passed.");
    return 0;
}
