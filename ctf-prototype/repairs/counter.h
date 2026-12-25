/* Station helpers. One mutex guards the total. Always release it before returning. */
void lock_total(void);
void unlock_total(void);
long read_total(void);
void write_total(long new_total);
void credit(long amount);
