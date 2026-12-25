# Cedar Station · CS201 capture the flag

**New case · [The Great Cedar Station Outage](OUTAGE.md)**

At 03:17 the north depot stopped publishing updates. The dashboard was
green. The alarm printed twice. Follow shipment 41 across eight records
to explain the five minutes before someone restarted the depot by hand.

```sh
./ctf outage
./ctf open 13
./ctf evidence 13
```

There are 19 levels. Play any one on its own. Levels 0–7 are guided
investigations, 8–10 are [standalone repairs](REPAIRS.md), and 11–18
make up the outage. Each level has three hints. Keep a flag and a short
**Explain** response. The **Try it** questions are optional.

### First time in assembly?

A station sends one line and exits. The debugger shows a much larger exit
status than the shell does. Where did the rest of the number go?

Start with `./ctf open 0`.

| When you're ready | Levels | What you'll use |
|---|---|---|
| After Lecture 4 | 0 | `hello.s`, `firstfixed.s`, registers |
| After Lecture 5 | 1 | Comparisons, loops and Lecture 2's bit operations |
| After Lecture 6 | 8 | Repair an assembly procedure call |
| After Lecture 7 | 2–4 | Array addresses, fields, function calls and local storage |
| After Lecture 11 | 9, 13 | Repair a shared counter and audit a shipment |
| After Lecture 12 | 14 | Diagnose a stalled publication from thread snapshots |
| After Lecture 13 | 16 | Simulate cache behavior and measure locality |
| After Lecture 15 | 12 | Investigate pipe EOF across three processes |
| After Lecture 16 | 15 | Reproduce an alarm with fork and buffered output |
| After Lecture 17 | 17, then 11 | Adapt the file copy loop to short sends, then assemble lines per client |
| After Lecture 18 | 5–7 | ELF, dynamic linking and Lecture 14's page permissions |
| After Lecture 19 | 10 | Repair C ownership and cleanup |
| After Lecture 21 | 18 | Repair moves and borrows in Rust |

## Getting started

Use the course x86-64 Linux environment. You'll need glibc, Python 3.8+, GDB,
GNU binutils, `xxd` and access to `/proc/self/maps`. The archive contains
built programs. If you're working from the source repository, run `make` in
`ctf-prototype` first with GCC and GNU Make. C and assembly repairs require
GCC and GNU ld. Only Level 18 needs `rustc` with Rust 2021 support. All
eight outage tasks run locally. No account or live network is needed.

### Using the console

Start with `./ctf` at the shell. At the `cedar>` prompt, try these
commands one at a time.

```text
open 0
guide 0
hint 0
progress
quit
```

The same commands work directly from the shell, for example
`./ctf hint 0`. Use the shell for GDB, your editor and running the level
programs. Inside the console, omit the leading `./ctf` from check commands.

| Console command | What to expect |
|---|---|
| `outage` | Review the incident timeline. Each solved case adds a finding. |
| `evidence 13` | Inspect the shipment log. Each level from 11 to 18 has a record. |
| `verdict A B C D` | Use four level numbers to answer the questions in [OUTAGE.md](OUTAGE.md). |
| `open 8` | Prepare `work/invoice.s` on first use. Keep your edits on later visits. |
| `guide 8` | Read the contract, suggested trace and explanation prompt. |
| `hint 8` | Reveal one of three hints, from a question to a concrete strategy. No penalty. Use `hint 8 1` to reread the first. |
| `check 8` | Build and test your working copy. The starter should fail. |
| `note 8 I traced the first order.` | Append one line of evidence. Use `note 8` to read your notes. |
| `export cedar-log.md` | Create a new Markdown file with your flags, explanation prompts and notes. Use `export` alone to preview. |

Use a personal, writable copy of the station. Your hints, notes and flags
are saved locally in `.cedar/progress.json`. Keep that directory and
`work/` if you move the lab. Editing a completed repair marks it for a
recheck. An export leaves your source files in `work/`. Include your
repaired files with your log if assigned. You can also use
[WORKSHEET.md](WORKSHEET.md) for diagrams and traces.

### Submitting observations for Levels 0–7

Replace the field names on each **Check** line with your values in order.
For example, if a different puzzle asked for a count of 6, a full status of
258 and a shell status of 2, you'd type `./ctf check 0 6 0x102 2` at the
shell. That example won't earn a flag here. Use decimal or hex with a
`0x` prefix. Retry as often as you like. The original `./check.py`
also works as a standalone checker for these eight levels without saving.

**In GDB**, type one line at a time at the `(gdb)` prompt. The supplied
`.gdbinit` selects the AT&T syntax used in class. Answer **n** if asked to
download debugging information. Use `quit` to return to the shell before
running the checker or starting a different level.

| GDB command | What it does |
|---|---|
| `disassemble name` | Show instructions with the constants in your build |
| `break *name`, then `run` | Stop just **before** the instruction at that label |
| `x/i $pc`, then `stepi` | Show the next instruction, then execute it |
| `continue` | Run to the next breakpoint or exit |
| `p/d $rdi` or `p/x $rdi` | Print a register in decimal or hex. Assembly uses `%rdi` |
| `x/4xb $rsi` | Read four bytes in hex, starting at the address in the register |

If GDB says it can't trace the process, check that you're on a machine
where you can debug your own programs. If you're stuck, save the command,
the actual message and the last value that matched your prediction.

## 0 · The quiet syscall

**Find** the byte count passed to `write`, the full status passed to `exit`
and the status the shell receives. Run these commands at the shell.

```sh
./level0_syscall
echo $?
gdb -nx -x .gdbinit ./level0_syscall
```

Record the number from `echo`. Each new command replaces the previous exit
status. Now stop at the two syscalls.

**GDB**
```text
break *send_banner
break *sign_off
run
info registers rax rdi rsi rdx
x/8cb $rsi
continue
info registers rax rdi
x/2xb $rbx
```

At the first stop, read the registers as `write(fd, address, count)` in
`%rdi`, `%rsi`, `%rdx`. The syscall number is in `%rax`. The eight
characters you examined are just a preview. This message uses `.ascii` and
includes a newline. Does the count agree with what you see?

At the second stop, `exit` takes just one argument in `%rdi`. Here `lea`
calculated the address in `%rbx`. The instruction `movzwl (%rbx), %edi`
read two bytes at that address and filled the higher bits with zeros.
On this machine, bytes `34 12` in increasing address order would give
`0x1234`. Which of your two bytes did the shell keep?

**Check** · `./ctf check 0 count full_status shell_status`

**Explain** · Record the meaningful registers at both stops. Use your two
bytes to explain the difference between the exit argument and `$?`.

## 1 · The AT&T trap

**Find** the byte that passes the gate, written first as an unsigned value
and then as a signed eight-bit value. You only need to read the instructions
inside `check_gate`. The checker handles input and the surrounding calls.

At the shell run `gdb -nx -x .gdbinit ./level1_branches`. At the GDB prompt
type `disassemble check_gate`. You can solve this one without running it.

1. Circle each `cmp` followed by a jump to the failure path. The low byte
   of `%rdi` is `%dil`. Read `cmp S,D` as setting flags for `D - S`.
   `jge` jumps for signed `D >= S`. `jb` jumps for unsigned `D < S`.
   Write the opposite condition for each to stay in the puzzle. For a byte
   with the top bit set, subtract 256 from its unsigned value to read it
   as signed. This applies to the immediate in the comparison too.
2. `movzbl` copies the unsigned byte into a wider accumulator. Track
   `%ecx` to count loop iterations. `dec` subtracts one and `jne` repeats
   while that result is nonzero. The last `cmp` before `sete` gives the
   target. Equality here means success.
3. Work backward one iteration at a time. Then check the byte against
   both comparisons and run the loop forward on paper.

**One practice round** · Suppose the loop shifted left once and XORed
with 5 to get 9. Undo the XOR first, giving `9 ^ 5 = 12`. Then
`12 >> 1 = 6`. Check it with `(6 << 1) ^ 5 = 9`. This works here because
the accumulator is wide enough to keep all the shifted bits. Use the
constants from your disassembly for the real loop. GDB can do arithmetic
for you with `p/x (9 ^ 5) >> 1`.

**Check** · `./ctf check 1 byte signed_value`

**Explain** · Show the allowed interval and the accumulator after each
round. Why can the same byte pass both kinds of comparison?

## 2 · Stride and structure

**Find** the selected reading's byte offset from the start of the entire
array and its unsigned value. Remember the array from `addArray3.s`?
Each element here is a record containing several fields. In this level and
the next, a C helper calls the assembly routine and checks two numbers.
You can ignore the helper and run GDB with no program arguments.

At the shell run `gdb -nx -x .gdbinit ./level2_stride`.

**GDB**
```text
break *read_record
run
disassemble puzzle
info registers rbx rcx
x/4xg $rbx
x/32xb $rbx
```

Those last two commands show the same memory as four eight-byte groups
and as individual bytes. Look at the first three loads at `read_record`.
The tag, count and reading are unsigned. `movzbl` reads one byte,
`movzwl` reads two and a `mov` into `%edx` reads four. Mark their starting
positions inside one record. A gap between fields is padding.

For example, `2(%rbx,%rcx,8)` with index 1 is at offset
`1 × 8 + 2 = 10` from the array start. Use **your index and the reading's
displacement**. Predict the value from the four bytes, least significant
byte first. Then type `stepi 3` and `p/x $edx` to check.

**Check** · `./ctf check 2 offset reading`

**Explain** · Sketch one record with byte positions, mark padding and
show how the address and four bytes give your answer.

**Try it** · Why does `puzzle` save and restore `%rbx`?

## 3 · The clobbered frame

**Find** the positive distance in bytes between two consecutive `product`
frame pointers and the final product returned to the original caller.

**If you skipped recursion in class**, start here. Imagine two copies of
Lecture 6's `funStack.s` function, each with its own local storage. The
first pauses to call the second. Here both calls run the same code.
For example, `product(2)` saves 2 at `-8(%rbp)` and calls `product(1)`.
That call has its own `%rbp`, saves 1 and returns 1 in `%rax`. Back in
the first call, `-8(%rbp)` once again holds 2. The multiply gives 2.
Try extending this trace by one call before opening GDB. In the listing,
`je` selects the base case when the argument equals 1. The instruction
`imul -8(%rbp), %rax` multiplies the child's result by the saved argument.

At the shell run `gdb -nx -x .gdbinit ./level3_frames`.

**GDB**
```text
break *frame_ready
run
disassemble product
info registers rdi rbp rsp
set $outer = $rbp
x/4xg $rbp-16
continue
info registers rdi rbp rsp
x/4xg $rbp-16
p/d $outer - $rbp
```

`$outer` is a GDB variable holding the first frame pointer. For each stop,
read the four eight-byte slots from low to high. Start at `%rbp - 16`.
Which slot holds the argument? Which one links to the previous frame?
Account for the bytes used by `call`, `push` and `sub`.

Predict the product from the first `%rdi`. To check it in this session,
disable the first breakpoint and stop when each child returns.

**GDB**
```text
disable 1
break *after_child
continue
info registers rax rdi
x/1dg $rbp-8
stepi
p/d $rax
```

Repeat from `continue` through `p/d $rax` once per multiply. There is one
fewer multiply than the original argument. The last result is the one to
submit. `leave` restores the caller's frame pointer and `ret` resumes the
caller. You can stop before the C helper checks its arguments. If you continue past the last multiply,
the helper prints a reminder because you ran without command-line arguments.

**Check** · `./ctf check 3 frame_distance product`

**Explain** · Label both frames and show one multiply. Why use the saved
value instead of trusting `%rdi` after a call?

## 4 · Beyond the buffer

**Find** two signed offsets from the frame pointer in `pack`, then the
longest label that fits. Run `./level4_stack_layout Cedar` twice. Does
moving the whole frame change the distance between its fields?

At the shell run `gdb -nx -x .gdbinit ./level4_stack_layout`.

**GDB**
```text
break display
run
up
info registers rbp rsp
p &item.name
p &item.route
p sizeof item.name
```

`up` selects the caller, which should say `pack`. Use three addresses from
that one frame. Subtract the frame pointer **from** each field's address.
For instance, `0x7ff0 - 0x8000` is `-0x10`. In GDB,
`p/d (long)&item.name - (long)$rbp` does the subtraction in bytes.

Read the length check in `level4_stack_layout.c`. A C string ends with a
zero byte, and `strlen` excludes it. Predict the longest label and test
your prediction with that many ASCII letters, then one more, as the
argument in place of `Cedar`. The program rejects oversized labels before
copying them.

**Check** · `./ctf check 4 name_offset route_offset max_length`

**Explain** · Mark the two fields, saved frame pointer and return address
on a diagram. Use your two tests to explain the boundary.

**Try it** · A stack canary is a guard value checked before returning.
Find `__stack_chk_fail` in `disassemble pack`. Why might changing an adjacent
field leave the guard unchanged?

## 5 · No symbols, no problem

**Find** the virtual address, file offset and bytes of the conditional
jump that chooses between two outputs. This program has been stripped.
You can read it with the following shell commands. Leave the file intact.

```sh
./level5_elf_patch
./level5_elf_patch one two
readelf -hW level5_elf_patch
readelf -SW level5_elf_patch
objdump -d -j .text level5_elf_patch
```

1. Find the entry point in the ELF header. It starts the runtime setup.
   The argument-count decision happens later. In the second run, how many
   strings are in `argv` including the program name? Look in the disassembly
   for a `cmp` or `cmpl` with that immediate, written in hex.
2. Read the **next** line. In a sample line `40202a: 74 08  je 402034`,
   the jump lives at `0x40202a`, its bytes are `7408`, and `402034` is
   where it could go. Keep the bytes in the order printed.
3. Find the `.text` row in the section table from `readelf -SW`. Its
   `Address` and `Off` columns are hex. Subtract the section address from
   your jump address, then add the section file offset. For the sample
   above, a section starting at address `0x402000` and offset `0x2000`
   would put the jump at `0x202a` in the file.
4. Check with `xxd -g1 -l 8 -s OFFSET level5_elf_patch`, replacing
   `OFFSET` with your computed value including `0x`. The first bytes
   should match the jump. Submit just that instruction's bytes.

**Check** · `./ctf check 5 address file_offset bytes`

**Explain** · Show the jump line, the calculation and the matching bytes.

**Try it** · Which output corresponds to the taken jump?

## 6 · Who answered the call?

**Find** which two library functions the loader resolves for `main`, in
first-use order, and the filename of their shared library. Start at the shell.

```sh
objdump -d --disassemble=main level6_dynamic_link
readelf -rW level6_dynamic_link
env -u LD_BIND_NOW -u LD_DEBUG_OUTPUT LD_DEBUG=bindings ./level6_dynamic_link 2>&1 | grep 'binding file ./level6_dynamic_link '
```

- In `main`, write down the distinct names on `call` lines ending in
  `@plt>`. Read the C source to predict the path with no arguments.
  A function can have multiple call sites.
- The middle command lists relocations. Look for `JUMP_SLOT` rows with
  those names. Each describes a place to store a function address.
- The last command requests a loader trace, combines both output streams
  and keeps lines about this program. With lazy binding, the first call
  triggers a lookup through a short piece of code called a PLT stub.
  Read the two matching lines from top to bottom. Ignore startup functions.

For example, a line containing `binding file ./demo ... to /lib/libdemo.so.1
... symbol 'greet'` means that `libdemo.so.1` supplies `greet`. Submit names
without `@plt`, and the library filename with its version suffix.

**Check** · `./ctf check 6 first_call second_call library`

**Explain** · Match each call to its loader line. Which listing tells you
the actual order of first use?

**Try it** · Why doesn't the raw `write` in Level 0 need a PLT entry?

## 7 · Five addresses in one process

**Find** the permissions of each address in the order the program prints
them. Start with one run of `./level7_nx_permissions`. It prints five
addresses, then matching rows from its own process map. Keep that output
together. The next run may use different addresses.

A row beginning `5000-6000 r--p` covers addresses from `0x5000` up to
but excluding `0x6000`. It contains `0x5ffe`. Read the first three
characters as read, write, execute, with a dash for a missing permission.
The fourth character describes sharing. For this sample you'd enter `r--`.

Match each address by range, even if a row has no filename. Several
addresses can share a row. Once you've made your predictions, compare
with the ELF view at the shell.

```sh
readelf -SW level7_nx_permissions
readelf -lW level7_nx_permissions
```

Use the section-to-segment table at the bottom of the second listing to
locate each named section in a `LOAD` segment. To find segment 03, for
example, count **all** program header rows from 00, including the non-LOAD
rows. Read the flags on that row. ELF uses `E` for execute, where the running process shows `x`.
The stack has its own mapping. Compare that row with `GNU_STACK`.
Use section names to connect these views because the program's load
address can change.

**Check** · `./ctf check 7 text rodata data bss stack`

**Explain** · Complete the table. Which samples can the program write to?
Can it fetch instructions from any of those same pages?

**Try it** · Compare `MemSiz` and `FileSiz` on the writable segment.
How could the zero-filled end of `.bss` occupy a page with no filename?
