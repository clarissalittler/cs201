CC = gcc
CFLAGS = -std=gnu17 -Wall -Wextra -g -O0
PROGRAMS = 01_double_free 02_dangling_realloc 03_return_local 04_errno_sum

all: $(PROGRAMS)

%: %.c
	$(CC) $(CPPFLAGS) $(CFLAGS) $< $(LDFLAGS) $(LDLIBS) -o $@

# The same programs under AddressSanitizer: the bugs become loud.
asan: $(PROGRAMS:%=%_asan)

%_asan: %.c
	$(CC) $(CPPFLAGS) $(CFLAGS) -fsanitize=address -fno-omit-frame-pointer $< $(LDFLAGS) $(LDLIBS) -o $@

# Run each C program; the first three are wrong on purpose.
demo: all
	-./01_double_free
	-./02_dangling_realloc
	-./03_return_local
	./04_errno_sum numbers.txt
	-./04_errno_sum bad-numbers.txt
	-./04_errno_sum no-such-file.txt

# The Rust examples need cargo (not installed on the lab machines).
rust:
	cd ownership && cargo build

clean:
	rm -f $(PROGRAMS) $(PROGRAMS:%=%_asan)
	-cd ownership && cargo clean

.PHONY: all asan demo rust clean
