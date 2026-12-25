#include "counter.h"

/* Add one delivery to the station total. Other workers can call credit too. */
void credit(long amount) {
    lock_total();
    long before = read_total();
    unlock_total();

    lock_total();
    write_total(before + amount);
    unlock_total();
}
