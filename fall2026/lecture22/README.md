# Lecture 22: Rust: fearless concurrency, and what it doesn't fix

[Agenda](Agenda.org) · [Term overview](../README.md)

The second Rust lecture, after [lecture 21](../lecture21/README.md). Rust makes
data races compile errors, through `Send` and `Sync` and a `Mutex` that owns
its data, but deadlock is still logic you design out: the naive philosophers
compile without a warning and still deadlock.

The examples are a Cargo package in `concurrency/` and use the standard library
only, so `cargo build` works offline. `make` builds them in release mode;
`make errors` shows the compile errors from `concurrency/broken/`, where every
file is meant not to compile.

```
cd concurrency
cargo run --release --bin 01_spawn
cargo run --release --bin 02_counter            # Mutex vs atomic vs no sharing
cargo run --release --bin 03_handoff            # the condvar handoff in Rust
cargo run --release --bin 04_bb_condvar 3 2 8   # bounded buffer with two Condvars
cargo run --release --bin 05_bb_channel 3 2 8   # same buffer as a sync_channel
cargo run --release --bin 06_dp_naive 5 1000 1000   # deadlocks, watchdog prints the cycle
cargo run --release --bin 07_dp_ordered 5 1000 1000 # never deadlocks
cargo run --release --bin 08_dp_waiter 5 1000 1000  # never deadlocks
cargo run --release --bin 09_scoped_sum 4
cargo run --release --bin 10_echo_server 8080       # then: nc localhost 8080
sh broken/show-errors.sh
```

`src/lib.rs` holds the dining-philosophers driver and a counting `Semaphore`
built from `Mutex` and `Condvar`, since std has none. Each philosopher file is
a few lines, so `diff src/bin/06_dp_naive.rs src/bin/07_dp_ordered.rs` shows the
whole fix. The philosopher programs take the number of philosophers, meals each
and the pause in microseconds between forks; exit status 2 means the watchdog
saw a deadlock.

`playground/` has single-file copies of 06, 07 and 08 with the driver inlined,
for the Rust Playground. They default to 5 philosophers, 200 meals and a
1000 µs pause, so the naive one deadlocks on the first try.

`philosophers_naive.rs`, `philosophers_ordered.rs` and `philosophers_waiter.rs`
are shorter versions with no driver or watchdog. Each one is a single file with
one `main`, an `Arc<Vec<Mutex<u32>>>` of forks shared by `thread::spawn`
threads, the same `Arc<Mutex<T>>` pattern as `02_counter`. The waiter adds a
ten-line `Semaphore` built from `Mutex` and `Condvar`. Build each one with
`rustc`, or paste it into the Playground. The naive one prints that all five
philosophers hold their left fork, and then it hangs until you press Ctrl-C.
`diff philosophers_naive.rs philosophers_ordered.rs` shows the fix is one line.
The waiter with `Semaphore::new(N)` instead of `N - 1` deadlocks again. In
testing, naive and waiter with `N` seats deadlocked in 3 of 3 runs, and
ordered and waiter finished in 3 of 3.

Agenda.org is the outline to teach from; preparation and pacing notes follow below.

## What Rust catches

| Bug | C | Rust |
|---|---|---|
| Data race on shared memory | compiles | compile error |
| Using data without its lock | compiles | compile error: the data is inside the `Mutex` |
| Forgetting to unlock | compiles | can't happen: the guard unlocks on drop |
| Forgetting `sem_post` | compiles | can't happen with our `Permit` type |
| Spurious wakeup handled with `if` | compiles | `wait_while` loops for you |
| Deadlock from lock order | compiles | compiles: `06_dp_naive` |
| Starvation | compiles | compiles |

## What the philosophers did when tested

- `06_dp_naive 5 1000 1000`: deadlocked before anyone ate, every run.
- `06_dp_naive 5 1000 0`: finished 10 out of 10 runs. Rust's mutex is quick
  enough that the window rarely opens at this size, unlike the C version.
- `06_dp_naive 5 3000 0`: deadlocked 3 out of 10 runs.
- `06_dp_naive 5 100000 0`: deadlocked 5 out of 5.
- `07_dp_ordered` and `08_dp_waiter` never deadlocked, including 500,000 meals
  at gap 0 and N = 2.
- Exercise check: with `Semaphore::new(n)` in `08_dp_waiter.rs`, 5 out of 5 runs
  at gap 1000 deadlocked.

On a 4-core machine, `02_counter` took about 180 ms with the `Mutex`, 60 ms with
the atomic and under 1 ms with no sharing (8 threads x 200,000).

## Preparation

Same setup as lecture 21: students use their own Rust install or the
[Rust Playground](https://play.rust-lang.org/), and nothing graded depends on
Rust. In the Playground, pick Release for `04_bb_condvar` and `05_bb_channel`,
which take about 5 seconds each in Debug, and use the `playground/` copies of
the philosophers. `10_echo_server` needs a terminal and `nc`, so show it as a
demo.

## Pacing notes

These are approximate allowances for the 2:00 to 4:50 class, including the break
and time to catch up. The agenda follows the topic flow rather than a stopwatch.
If you run short, cut the last segment.

- 10 min: hook with `c1_racy_counter`.
- 20 min: threads with `01_spawn` and `c2_rc_not_send`.
- 25 min: shared state with `02_counter`, `c3` and `c4`.
- 25 min: condition variables with `03_handoff`.
- 10 min: break.
- 25 min: bounded buffer with `04_bb_condvar` and `05_bb_channel`.
- 30 min: dining philosophers, 06 to 08 and `src/lib.rs`.
- 15 min: scoped threads with `09_scoped_sum`.
- 10 min: wrap with the `10_echo_server` demo and the table above.

## Exercise and check questions

Ungraded; Playground users edit `playground/08_dp_waiter.rs`. In
`08_dp_waiter.rs`, change `Semaphore::new(n - 1)` to `Semaphore::new(n)`.
Predict, then run with gap 1000.

1. Why is `Arc<Mutex<T>>` two types instead of one?
2. Why does `Rc` fail to compile in a spawned thread while `Arc` works?
3. In `05_bb_channel`, how do the consumers know the producers are done?
4. `06_dp_naive` compiles cleanly. Which Coffman condition does 07 break, and which does 08 break?
