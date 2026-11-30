# Lecture 21: Rust: ownership, borrowing, and errors as values

[Agenda](Agenda.org) · [Term overview](../README.md)

The first of two lectures that carry the C, assembly and concurrency units into
Rust. Students haven't seen Rust in CS 201 before this.

Build the C examples with `make` in this directory and run them with
`make demo`; `make asan` builds the same programs under AddressSanitizer, and
`make clean` removes both. The C files need only gcc, so they run on the
course server as usual.

The Rust examples are a Cargo package in `ownership/` and use the standard
library only, so `cargo build` works offline. They need Rust 1.73 or newer,
which any fresh rustup install is well past.

```
cd ownership
cargo run --bin 01_move             # moves, clone, Copy, watch Drop run once
cargo run --bin 02_borrow           # & and &mut; watch a Vec's buffer move as it grows
cargo run --bin 03_slices           # String vs &str, fat pointers, size_of table
cargo run --bin 04_option_enum      # enums as checked tagged unions; Option<&T> is 8 bytes
cargo run --bin 05_result -- ../numbers.txt       # total = 100
cargo run --bin 05_result -- ../bad-numbers.txt   # line 3: invalid digit
cargo run --bin 05_result -- nope.txt             # No such file or directory
sh broken/show-errors.sh            # every compile error, one file at a time
```

`ASAN_OPTIONS=detect_stack_use_after_return=1 ./03_return_local_asan` makes
AddressSanitizer catch the returned stack address.

Agenda.org is the outline to teach from; preparation and pacing notes follow below.

## Examples

| C bug | What the C program did | Rust |
|---|---|---|
| `01_double_free.c` | `free(): double free detected`, abort | `01_move.rs`, `broken/b1_use_after_move.rs` (E0382) |
| `02_dangling_realloc.c` | `*first` printed garbage after realloc moved the buffer; ASan: heap-use-after-free | `02_borrow.rs`, `broken/b2_push_while_borrowed.rs` (E0502) |
| `03_return_local.c` | `*p = -1 (expected 42)` at -O0, `32766` at -O2, no warning | `broken/b3_return_local.rs` (E0515) |
| `04_errno_sum.c` | Works, but only because every errno and `*end` check is there | `05_result.rs`, `broken/b6_ignore_result.rs` (E0308) |

`broken/b4_two_mut.rs` (two live `&mut`) and `broken/b5_missing_case.rs`
(a `match` that misses a variant) have no C twin. Everything in `broken/` is
meant not to compile.

## Preparation

The lab machines don't have Rust, so students install it on their own laptops,
and nothing graded depends on Rust. Send the install note ahead of class:

- rustup from https://rust-lang.org/tools/install/. On macOS and Linux it is one
  curl command; on Windows it is rustup-init.exe, which may also ask to install
  the Visual Studio C++ build tools, a large download worth doing beforehand.
- Check: `cargo new hello`, then `cargo run` inside it, prints `Hello, world!`.
- No install, or it broke: the [Rust Playground](https://play.rust-lang.org/)
  runs every example here except `05_result.rs`, which reads a file named on
  the command line. Paste the file in.

## Pacing notes

These are approximate allowances for the 2:00 to 4:50 class, including the break
and time to catch up. The agenda follows the topic flow rather than a stopwatch.
If you run short, cut the last segment.

- 15 min: hook. `make demo`, then `make asan`. Which of these would code review catch?
- 15 min: Rust in 15 minutes in a fresh cargo project; students follow locally or in the Playground.
- 25 min: ownership and moves with `01_move` and `b1`.
- 30 min: borrowing with `02_borrow`, `b2`, `b4`, then `b3` next to `03_return_local.c`.
- 10 min: break.
- 20 min: slices as fat pointers with `03_slices`.
- 25 min: enums and `Option` with `04_option_enum` and `b5`.
- 25 min: `Result` and `?` with `04_errno_sum.c` next to `05_result` and `b6`.
- 5 min: preview: what happens to these rules when threads share data?

## In-class exercise and check questions

Ungraded, and it works in the Playground: fix `b2_push_while_borrowed.rs` three
ways (copy the value out, clone, or take the reference after the loop) and say
which one the C programmer should have written.

1. Why does `let s2 = s1` not copy the string's bytes, and why can't `s1` be used afterwards?
2. A function takes `&mut Vec<i32>`. What can the caller not do while the call is running, and which C bug does that prevent?
3. Why is `size_of::<&str>()` 16 but `size_of::<&i32>()` 8?
4. What does the `?` operator do when the `Result` is `Err`?
