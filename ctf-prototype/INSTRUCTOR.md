# Running Cedar Station in CS201

Use [README.md](README.md) as the student guide and [WORKSHEET.md](WORKSHEET.md)
as a capture log. [REPAIRS.md](REPAIRS.md) covers standalone repairs. [OUTAGE.md](OUTAGE.md) covers the eight linked levels. [PLAN.md](PLAN.md) has the revised lecture alignment.

## Prepare a section

Build on the x86-64 Linux system where students will work, especially if the
server uses an older glibc than your laptop. Use GCC, GNU Make, binutils,
GNU tar, Python 3.8+, GDB and xxd. The checker uses only Python's standard
library. The full tests, key and Level 18 require rustc with Rust 2021
support. No packages or Cargo downloads are needed. Level 6 expects the glibc loader and Level 7 reads procfs.

```sh
make clean
make -j4
make test
make test-gdb
make key
make handout
```

- `make test` checks all 256 gate inputs, malformed submissions, correct and
  incorrect answers for every level, the two label boundaries, ELF stripping,
  the stack protector, dynamic relocations and page permissions. It also
  extracts a fresh handout to test saved sessions, exports, all seven
  broken starters, partial fixes, corrected programs, changed source,
  the four outage investigations and the final verdict.
- `make test-gdb` runs the student breakpoints for Levels 0–4 and 8. It needs a host
  that permits GDB to trace processes it starts. Run this on the teaching
  machine before scheduling the lab.
- `make key` runs the checks and prints the expected commands and flags for
  **this build** for Levels 0–7, then prints one tested patch for each
  repair plus observation commands and the case verdict. Other correct edits can earn different flags. Keep the output
  with the corresponding archive. Compiler and linker changes can alter
  offsets and instruction bytes.
- `make handout` writes `cs201-ctf.tar.gz`. The archive contains the binaries,
  source for reading alongside them except the stripped puzzle, the checker,
  console, debugger settings, student guides, worksheet, repair starters
  and student test drivers. It omits the build files, configuration,
  instructor tests, key, local saves and working copies.

Students can unpack the archive into a fresh directory with

```sh
tar xzf cs201-ctf.tar.gz
cd cs201-ctf
./ctf
```

This is open-book practice. The checker runs locally and students can read
it. Flags reflect the submitted observations or the tested repair source.
They are easy to share. Use the trace and explanation to assess understanding.
No scores, names or submissions leave the machine through the checker.

## Running a standalone repair lab

Students need GCC, GNU binutils and pthreads for repairs, including when
using the prebuilt archive. Give each student a writable extraction. With
an interactive console open, use a second terminal for the editor and GDB,
or quit the console and use shell commands like `./ctf check 8`.

1. Ask pairs to predict the first test outcome before opening the editor.
2. Have one partner trace, the other edit, then swap for the next level.
   Keep a failing trace and the smallest change that explains the new result.
3. Accept `./ctf export cedar-log.md` with the repaired source files or
   use the worksheet. The export includes explanations entered with
   `note`. It omits hint counts and source files. A flag alone doesn't
   establish that the student understands the repair.

The tester compiles and runs the student's own local code. It does not
isolate arbitrary submissions. Use it for individual practice. A five-second
run limit catches common hangs. `make clean` preserves `work/` and
`.cedar/`. Keep a separate extraction per term because the saved
investigation flags belong to the build where they were earned.

| Level | When and how long | Teaching point | What the tests exercise |
|---|---|---|---|
| 8 · The broken accountant | After [Lecture 6](../fall2026/lecture6/Agenda.org), 15–20 min | Preserve a live argument across a call. Relate this to `fun1.s` and `fun2.s`. | Variable rates and fees, call count, stack alignment and callee-saved registers |
| 9 · The vanishing delivery | After [Lecture 11](../fall2026/lecture11/Agenda.org), 15–20 min | The starter protects individual accesses but loses an update. Have students explain the gap between critical sections. | Two real pthreads wait after their first unlock. The starter always loses a delivery, though either worker may finish last. |
| 10 · The missing labels | After [Lecture 19](../fall2026/lecture19/Agenda.org), 15–25 min | Follow ownership through normal destruction and partial construction. | GNU ld wrappers count live blocks, simulate both allocation failures and check ownership order. No Valgrind installation is needed. |

The repair helpers are supplied infrastructure. Students edit only
`work/invoice.s`, `work/counter.c` and `work/label.c`. Understanding
barriers, linker wrapping and the assembly register test harness is
outside the required explanation. These time estimates await classroom use.

## The Great Cedar Station Outage · instructor spoilers

Use the case to practice choosing evidence. Start with `open` and
`evidence`, ask pairs for competing explanations and only then show
`guide`. Each record stands alone. For a shorter mystery after Lecture 16,
use 13, 14, 12 and 15. These four suffice for the verdict. The two network
repairs prepare students for Assignment 4 without requiring a server.
Add the Rust epilogue when the class reaches ownership.

| Level | Earliest use and estimate | What to listen for |
|---|---|---|
| 11 · Some Assembly Required | [Lecture 17](../fall2026/lecture17/Agenda.org), 25–35 min | One recount crosses A. B's complete command arrives while A has a prefix pending. Application acceptance needs separate evidence. |
| 12 · The Last Message | [Lecture 15](../fall2026/lecture15/Agenda.org), 15–20 min | The auditor must close its duplicate write end. It waits for a relay that needs EOF. The trial varies descriptor numbers and uses poll to observe the would-be hang. |
| 13 · The Missing Shipment | [Lecture 11](../fall2026/lecture11/Agenda.org), 10–15 min | Birch and Cedar finish 12–14 twice in aggregate. Bins 18–20 are absent. A tally proves coverage failure without proving the implementation defect. |
| 14 · Everybody Is Waiting | [Lecture 12](../fall2026/lecture12/Agenda.org), 10–15 min | A condition wait permits progress, B's recorder can release L, and C shows the first cycle. Both paths can adopt Q before L. |
| 15 · The Ghost Writer | [Lecture 16](../fall2026/lecture16/Agenda.org), 10–15 min | Follow the pending bytes through the fork. Ask what a second generation inherits. Use explicit modes on noninteractive terminals. |
| 16 · The Fastest Route | [Lecture 13](../fall2026/lecture13/Agenda.org), 15–20 min | Column indices 0 and 8 contend for set zero. Accept any timing order with a reasoned interpretation. The scanner finished before the freeze. |
| 17 · Return to Sender | [Lecture 17](../fall2026/lecture17/Agenda.org), 15–25 min | Only 37 bytes reached the desk. Retry the unsent suffix. EINTR preserves the offset. An error after partial success still matters. |
| 18 · Borrowed Time | [Lecture 21 examples](../fall2026/lecture21/ownership/src/bin/02_borrow.rs), 20–30 min | Read length before losing access, end the shared borrow before mutation, return an owned tag. The port postdates the incident. |

These are planning estimates. Adjust to the examples the class has
actually seen. The records are fictional. The pipe, cache and buffering
experiments run real local programs.

### When to assign each record

- **13, then 14.** After the chunk discussion in Lecture 11, have students
  translate the tally into the per-element check in [Assignment 3](../assignments/assignment3.md).
  A log of bad coverage cannot identify a missing lock. Save 14 for the
  two-lock example in Lecture 12. Ask a pair to act out one possible next
  step in each earlier sample before accepting a claim of deadlock.
- **16.** Redraw the two-set cache from Lecture 13 with four slots before
  timing [the larger scan](outage/route.c). Ask which block must leave
  the set. Students can read the tile order straight from the trace.
  No tiling algorithm or particular speedup is required.
- **12, then 15.** Start 12 after [fdPipe.c](../fall2026/lecture15/fdPipe.c).
  The guide introduces `dup` even if you skipped redirection. Ask for
  the descriptor sketch from the two original trials. The control socket
  and `poll` belong to the driver and can wait until Lecture 17.
  For 15 combine [fork](../fall2026/lecture8/fork_lifecycle.c) with
  [stdio buffering](../fall2026/lecture16/stdioBuffering.c). Ask for the
  prediction before running the explicit modes. The driver sets them.
- **17, then 11.** If Lecture 17 splits across meetings, start with 17
  once students have discussed short sends. Adapt [writeAll](../fall2026/lecture15/fdCat.c)
  and use the supplied rehearsal for the extra interruption rule. Wait for
  per-client state in the second half of Lecture 17 before 11. The
  [Assignment 4](../assignments/assignment4.md) echo examples skip framing.
  In 11, give credit for a correct split-line trace even if the pair
  needs more time for disconnects and overlong lines. The flag requires
  all three groups. Neither exercise requires writing a socket server.
- **18.** Wait for [moves](../fall2026/lecture21/ownership/src/bin/01_move.rs),
  [borrows](../fall2026/lecture21/ownership/src/bin/02_borrow.rs) and
  [slices](../fall2026/lecture21/ownership/src/bin/03_slices.rs).
  Ask students to identify the owner before accepting a compiler suggestion
  to clone. The checker compiles the student file alone first, then checks
  the interface, original allocation, byte counts and returned text.
  Students need no explicit lifetime annotations.

**Debrief** · Ask for the cause, a separate recovery failure and two
misleading observations before revealing the verdict. The bad coverage
prompted a recount. The lock cycle froze publication. The relay's
inherited writer prevented automatic recovery. The two alarm lines came
from one buffered message. A short send hid the reason. A lock-order
change and a send-loop repair address different problems.

The console saves the verdict with Level 14 and includes the reconstruction
in exports. All eight current flags and the verdict reveal the closing
shift note. Changing a relevant repair removes its finding until a recheck.
The automatic summary is supplied by the station. Grade the student's own
timeline, causal argument, and supporting traces separately.

## Change the first four puzzles

Create an untracked `local_config.h` here with any subset of these overrides.
Use plain integer literals and a short ASCII station name. Run the full build
sequence again after adding, editing or removing this file.

```c
#define STATION "Willow"
#define STATUS_WORD 0x451
#define GATE_BYTE 0xd2
#define RECORD_INDEX 1
#define DEPTH 6
```

The limits in `config.h` keep the status wider than one byte, the gate
solvable, the array index within bounds and the recursion short. Level 1
assembles its comparison target from the chosen byte. Levels 2 and 3 use
a C driver to check a pair returned by assembly in %rax and %rdx. The
checker runs those binaries with decimal arguments after normalizing input.

## Discussion prompts

| Level | Listen for |
|---|---|
| 0 | The syscall number determines which registers matter. The write count includes the newline. A normal shell exit status retains the low byte. |
| 1 | Signed and unsigned comparisons use different conditions on the flags. The accepted byte range is the intersection. Each loop round preserves information here because the accumulator is wide enough. |
| 2 | One padding byte aligns the count. The record stride and field displacement serve different purposes. The 32-bit load clears the upper half of %rdx. |
| 3 | A call saves a return address, the prologue saves %rbp, and the local reservation maintains alignment. The saved argument survives recursive calls. Returning releases the frame without promising to erase it. |
| 4 | A 12-byte array holds an 11-byte name plus NUL. The length check protects the adjacent field. A canary comparison only detects a change to the guard. PIE permits the image base to vary under ASLR. |
| 5 | The entry point starts runtime setup. The argument-count decision is later in the code. File and virtual positions advance by the same amount inside the file-backed section. |
| 6 | Call order can differ from relocation order. The first lazy call resolves its slot through the dynamic loader. Level 0 has no libc dependency. |
| 7 | The loader maps segments. Zero-filled data can extend beyond the file. The stack is a separate mapping. None of the sampled pages is both writable and executable on the intended build. |

## When to assign each level

The timing below follows the Fall 2026 agendas and the readings linked from
the lecture READMEs. Treat the estimates as planning ranges until you have
student timings. Assign one level at a time. In particular, preserve the
Assignment 2 workshop in Lecture 7.

| Level | Earliest independent practice | Evidence students have seen | What the guide supplies |
|---|---|---|---|
| 0 | After [Lecture 4](../fall2026/lecture4/Agenda.org), 10–15 min | `firstfixed.s`, `hello.s`, Module 3 lessons 4 and 10 | Two breakpoints, the register order and a different two-byte example |
| 1 | After [Lecture 5](../fall2026/lecture5/Agenda.org), 15–20 min | [Lecture 2](../fall2026/lecture2/Agenda.org) XOR cancellation, `cmp1.s`, `sumLoop.s`, Module 4 lesson 1 | Read just the gate. Work backward one round before trying all three. No raw input, shell escapes or calling convention required. |
| 2 | After [Lecture 7](../fall2026/lecture7/Agenda.org), 10–15 min | `addArray3.s` gives the stride in Lecture 5. Module 4 lesson 7 and Lecture 7 add field offsets and padding. | A load-width reference, a different indexing example and a byte grid |
| 3 | After Lecture 7, 15–25 min | [Lecture 6](../fall2026/lecture6/Agenda.org) `funStack.s`, Module 4 lessons 5–6. Lecture 7's `fact.s` is optional. | A two-call trace and a breakpoint on the way back up. If the class skipped recursion, draw the two frames together before independent work. |
| 4 | After Lecture 7, 10–15 min | Lecture 6 frame diagram and Module 4 lessons 7–8 | How to select the caller, subtract addresses and choose boundary tests. Guard details are optional. |
| 5 | After [Lecture 18](../fall2026/lecture18/Agenda.org), 15–20 min | Lecture 5 branches and Lecture 18's ELF header, strip and disassembly examples | A sample branch with separate instruction address, bytes and destination, followed by a worked offset calculation |
| 6 | After Lecture 18, 10–15 min | Lecture 18's binding trace and Module 9 lesson 2 | A ready-to-run filter and an annotated example. Students match names and order without having to reconstruct PLT/GOT internals. |
| 7 | After Lecture 18, 15–20 min | [Lecture 14](../fall2026/lecture14/Agenda.org) permissions, Lecture 18 section-to-segment mapping, Module 9 lesson 1 | One sample interval, the ELF/runtime flag translation and a table that keeps the stack separate |

**Before assigning.** Ask for a quick prediction first. For Level 1, have
students tell you what an eight-bit 0xff means under each interpretation.
For Level 3, ask them to point to the saved argument in one frame before
drawing two. For Level 5, ask which number on the example line is the
address of the instruction. If a pair stalls, model that one move and let
them apply it to the puzzle.

The Lecture 18 agenda references `LinkerSteps.md`, `peek.sh`, `dice` and
`whereami` examples absent from this checkout. The handout supplies the
commands, programs and sample interpretations for Levels 5–7. If those
demos didn't run in class, lead with the worked examples in the guide.

**Assessing the work.** Look for a reproducible observation and a correct
connection to the machine model. A student who gets the arithmetic right
but swaps two fields in the command should be able to correct the entry
without redoing the lab. The checker identifies one mismatch at a time.
The worksheet covers the required explanation. Keep the guide's **Try it**
questions for extension or discussion.
