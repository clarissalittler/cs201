# CS201 Assembly & Code Execution Exercise Plan

The [student guide](README.md), [capture log](WORKSHEET.md) and [instructor notes](INSTRUCTOR.md) implement this plan.

The 19 levels follow the Fall 2026 schedule. Eight introductory investigations
and three standalone repairs lead into an eight-record outage investigation.
Each level also works as a separate lab.

## 1. Course Placement & Pacing

| Unit | Target Lectures | Format | Focus |
|---|---|---|---|
| **Part A · Reading and tracing assembly** (Levels 0–1) | Level 0 after Lecture 4, Level 1 after Lecture 5 | In-class lab / companion to `assignments/assignment2.md` | Registers, syscalls, flags, jumps and bit operations |
| **Part B · Memory layout and calls** (Levels 2–4) | After Lecture 7 | Short lab / guided GDB workshop | Array indexing, field offsets, nested calls and bounded strings |
| **Part C · ELF, linking and memory protections** (Levels 5–7) | After Lecture 18, drawing on Lecture 14 | Late-term workshop or optional capstone | Stripped binaries, dynamic symbol resolution, and page-level `R/W/X` permissions |

---

## 2. Level-by-Level Design Plan

### Part A · Core assembly (Lectures 4–5)

* **Level 0 — Syscalls & Data Sections (Lecture 4)**
  * *Learning goal:* Trace `_start`, raw Linux syscalls (`write`, `exit`), `mov` vs. `lea`, and 8-bit exit-code truncation (`$?`).
  * *Design:* A small hand-written GAS binary (`level0_syscall.s`) that prepares register arguments and `.rodata` addresses before invoking `syscall`, requiring students to inspect register state and memory lengths in GDB.
  * *Student deliverable:* Record the relevant registers before each syscall and relate the exit argument to the shell status.

* **Level 1 — Flags, Branches & Bitwise Ops (Lectures 1–2, 5)**
  * *Learning goal:* Master AT&T `cmp src, dst` (`dst - src`) operand order, signed (`jl`/`jge`) vs. unsigned (`jb`/`jae`) conditional jumps, and two's complement bit patterns.
  * *Design:* A two-stage numeric gate (`level1_branches.s`) combining a signed comparison, an unsigned comparison, and a short XOR/shift loop in `.text`.
  * *Student deliverable:* Identify which jump is signed vs. unsigned and explain why a given bit pattern satisfies the branch condition.

### Part B · Memory layout and calls (after Lecture 7)

* **Level 2 — Scaled Addressing & Struct Layout (Lectures 5 & 7)**
  * *Learning goal:* Connect `(%base,%idx,scale)` addressing, little-endian byte order, and struct padding/alignment back to C data structures.
  * *Design:* A global array of padded records indexed via `(%rbx,%rcx,8)` and dereferenced at a fixed field offset.
  * *Student deliverable:* Draw the fields and padding of one record, show the offset calculation and decode the reading from four bytes.

* **Level 3 — Calling Conventions & Stack Frames (Lectures 6–7)**
  * *Learning goal:* Trace a single integer argument in `%rdi`, the result in `%rax`, and nested frames (`push %rbp; mov %rsp, %rbp`).
  * *Design:* A small recursive procedure (modeled on `fact.s`) that saves local state at `-8(%rbp)` across `call`/`ret`, with a worked two-call trace in case the optional recursion demo was skipped.
  * *Student deliverable:* Annotated stack diagram for two nested calls showing saved `%rbp`, return address, and local slots.

* **Level 4 — Stack Frame Layout & Boundaries (Lectures 6–7)**
  * *Learning goal:* Directly answer Lecture 7's question (*"What happens if a write goes beyond the end of its buffer?"*) by examining how local buffers, adjacent variables, saved `%rbp`, and return addresses sit in memory.
  * *Design:* A C program compiled with `-O0 -fno-omit-frame-pointer` so students can inspect the exact stack frame in GDB, measure field offsets and test when the program rejects a label before copying it.
  * *Student deliverable:* Draw the frame with signed offsets and explain the last accepted and first rejected label lengths. Canary inspection is optional.

### Part C · Linking, ELF and virtual memory (after Lecture 18)

* **Level 5 — Stripped ELF Inspection (Lecture 18)**
  * *Learning goal:* Navigate an executable without the ordinary symbol table using `readelf`, `objdump -d`, and `xxd`, tying directly to Lecture 18's ELF walkthrough.
  * *Design:* A stripped binary with a simple branch check; students locate the entry point and main logic from disassembly and identify the branch instruction bytes in `.text`.
  * *Student deliverable:* Address of the branch instruction, its machine-code encoding, and how it maps from file offset to virtual address.

* **Level 6 — Dynamic Linking & Symbol Resolution (Lecture 18)**
  * *Learning goal:* Observe the order of first-use symbol binding (`LD_DEBUG=bindings`).
  * *Design:* Match calls in `main` to the corresponding relocation entries and binding lines in a dynamically linked example.
  * *Student deliverable:* Annotated `LD_DEBUG=bindings` trace showing which shared object satisfies each external symbol.

* **Level 7 — Segment & Page Permissions (Lectures 14 & 18)**
  * *Learning goal:* Connect ELF `PT_LOAD` / `PT_GNU_STACK` segment flags (`R`, `W`, `X`) to hardware page-table enforcement (`SIGSEGV` on permission violation) and `W^X` design.
  * *Design:* Inspecting `readelf -l` and `/proc/<pid>/maps` on a test binary to compare readable, writable, and executable mappings, and seeing why modern systems separate data pages from code pages.
  * *Student deliverable:* Table comparing four section samples and a separate stack address with the live mapping permissions and ELF flags.

---

### Repair shop · independent practice

The [Cedar Station console](README.md) pairs each investigation and repair
with three optional hints, local progress and an exportable capture log.
Repair numbers preserve the original investigation sequence. They can be
assigned much earlier than the capstone. Each [repair](REPAIRS.md) asks for
a trace of the failure, a working edit and an explanation.

| Level | Earliest placement | Transfer to coursework |
|---|---|---|
| 8 · The broken accountant | Lecture 6 | Saving a live argument during an Assignment 2 procedure call |
| 9 · The vanishing delivery | Lecture 11 | Defining the full critical section for shared state in Assignment 3 |
| 10 · The missing labels | Lecture 19 | Tracking heap ownership through normal and error paths in the server project |

### The Great Cedar Station Outage · Levels 11–18

[The incident file](OUTAGE.md) extends the series with four independent
investigations and four repairs. A common shipment ID and timestamped
artifacts join the topics across lectures. Students distinguish the event
that triggered a recount, the cause of the freeze, the failed recovery
and a misleading log entry. The [instructor notes](INSTRUCTOR.md) map
each record to an agenda, an estimated duration and discussion goals.
The final verdict works after the four core findings. The other records
test alternative explanations and complete the shift handoff.

## 3. Authoring & Maintenance Workflow

* **Parameterized builds for reuse across terms:** Keep per-term target constants or messages in a separate untracked header (e.g., `local_config.h` listed in `.gitignore`) so the public repository only contains the clean templates and `Makefile`.
* **Consistent tooling:** Ship the two-line `.gdbinit` (`set disassembly-flavor att`, `set pagination off`) alongside the starter code so students always see AT&T syntax matching `assignments/assignment2-support/README.md`.
* **Emphasis on explanation:** Mirror the *"Explain one piece"* model from `assignments/assignment2.md`—requiring a short GDB trace, memory map, or stack diagram for each level ensures the exercise tests understanding of the machine model rather than guesswork.
