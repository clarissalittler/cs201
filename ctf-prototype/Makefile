CC = gcc
DEBUG_PATH = -fdebug-prefix-map=$(CURDIR)=.
ASFLAGS = $(DEBUG_PATH) -g -Wa,--gdwarf-4 -x assembler-with-cpp
CFLAGS = $(DEBUG_PATH) -std=c11 -O0 -g -Wall -Wextra -fno-omit-frame-pointer
HARDEN = -fstack-protector-strong -Wl,-z,noexecstack,-z,separate-code

RAW = level0_syscall level1_branches
PAIRS = level2_stride level3_frames
C_BINS = level4_stack_layout level5_elf_patch level6_dynamic_link level7_nx_permissions
BINS = $(RAW) $(PAIRS) $(C_BINS)
CONFIG = config.h $(wildcard local_config.h)

.PHONY: all test clean handout test-gdb key
all: $(BINS)

%.o: %.s $(CONFIG)
	$(CC) $(ASFLAGS) -include config.h -c $< -o $@

$(RAW): %: %.o
	$(LD) -z noexecstack -o $@ $<

$(PAIRS): %: %.o pair.c
	$(CC) $(CFLAGS) $(HARDEN) -fPIE -pie -o $@ pair.c $<

level4_stack_layout level7_nx_permissions: %: %.c
	$(CC) $(CFLAGS) $(HARDEN) -fPIE -pie -o $@ $<

level5_elf_patch: level5_elf_patch.c
	$(CC) $(CFLAGS) $(HARDEN) -fno-pie -no-pie -s -o $@ $<

level6_dynamic_link: level6_dynamic_link.c
	$(CC) $(CFLAGS) $(HARDEN) -fPIE -pie -fplt -fno-builtin -Wl,-z,lazy -o $@ $<

test: all
	python3 tests.py

key: all
	SHOW_KEY=1 python3 tests.py

test-gdb: all
	python3 test_gdb.py

handout: all
	tar --transform='s,^,cs201-ctf/,' -czf cs201-ctf.tar.gz README.md WORKSHEET.md .gdbinit check.py $(BINS) \
	    $(addsuffix .s,$(RAW) $(PAIRS)) pair.c level4_stack_layout.c \
	    level6_dynamic_link.c level7_nx_permissions.c

clean:
	$(RM) $(BINS) $(addsuffix .o,$(RAW) $(PAIRS)) cs201-ctf.tar.gz
