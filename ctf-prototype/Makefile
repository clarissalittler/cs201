CC = gcc
DEBUG_PATH = -fdebug-prefix-map=$(CURDIR)=.
ASFLAGS = $(DEBUG_PATH) -g -Wa,--gdwarf-4 -x assembler-with-cpp
CFLAGS = $(DEBUG_PATH) -std=c11 -O0 -g -Wall -Wextra -fno-omit-frame-pointer
HARDEN = -fstack-protector-strong -Wl,-z,noexecstack,-z,separate-code

RAW = level0_syscall level1_branches
PAIRS = level2_stride level3_frames
C_BINS = level4_stack_layout level5_elf_patch level6_dynamic_link level7_nx_permissions
BINS = $(RAW) $(PAIRS) $(C_BINS)
CONSOLE = ctf check.py repair.py missions.py incident.py REPAIRS.md OUTAGE.md
DEMOS = outage/ghost outage/route
RECORDS = outage/claims.txt outage/waits.txt outage/wire.txt outage/relay.txt \
          outage/alarm.txt outage/scan.txt outage/alert.txt outage/labels.txt
REPAIRS = repairs/invoice.s repairs/rate.s repairs/registers.s repairs/invoice_test.c \
          repairs/counter.c repairs/counter.h repairs/counter_test.c \
          repairs/label.c repairs/label.h repairs/label_test.c \
          repairs/stream.c repairs/stream.h repairs/stream_test.c \
          repairs/recovery.c repairs/recovery_test.c \
          repairs/transmit.c repairs/transmit.h repairs/transmit_test.c \
          repairs/dispatch.rs repairs/dispatch_test.rs
CONFIG = config.h $(wildcard local_config.h)

.PHONY: all test clean handout test-gdb key
all: $(BINS) $(DEMOS)

$(DEMOS): %: %.c
	$(CC) $(CFLAGS) $(HARDEN) -fPIE -pie -o $@ $<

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

test: handout
	python3 tests.py
	python3 test_station.py

key: handout
	SHOW_KEY=1 python3 tests.py
	SHOW_KEY=1 python3 test_station.py Station.test_repairs Station.test_records

test-gdb: all
	python3 test_gdb.py

handout: all
	tar --transform='s,^,cs201-ctf/,' -czf cs201-ctf.tar.gz README.md WORKSHEET.md .gdbinit $(BINS) \
	    $(CONSOLE) $(REPAIRS) $(RECORDS) $(DEMOS) outage/ghost.c outage/route.c \
	    $(addsuffix .s,$(RAW) $(PAIRS)) pair.c level4_stack_layout.c \
	    level6_dynamic_link.c level7_nx_permissions.c

clean:
	$(RM) $(BINS) $(DEMOS) $(addsuffix .o,$(RAW) $(PAIRS)) cs201-ctf.tar.gz
