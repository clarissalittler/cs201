#include <stdio.h>

extern long checked_invoice(long units, long fee);
long price, calls, misaligned, clobbered;

int main(void) {
    const long cases[][3] = {{4, 7, 3}, {0, 5, 3}, {6, 0, 2}, {4, -2, 7}, {4, 7, 9}};
    int failed = 0;
    for (size_t i = 0; i < sizeof cases / sizeof cases[0]; ++i) {
        long units = cases[i][0], fee = cases[i][1];
        price = cases[i][2];
        calls = misaligned = 0;
        long expected = units * price + fee;
        long actual = checked_invoice(units, fee);
        printf("units %ld, fee %ld, price %ld | expected %ld, got %ld\n",
               units, fee, price, expected, actual);
        if (clobbered) {
            puts("Restore any callee-saved registers you use before returning.");
            return 1;
        }
        if (calls != 1 || misaligned) {
            puts("Call rate exactly once with %rsp aligned to 16 bytes before call.");
            return 1;
        }
        failed |= actual != expected;
    }
    if (failed)
        return 1;
    puts("All station tests passed.");
    return 0;
}
