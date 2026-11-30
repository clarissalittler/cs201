// Self-contained copy of lecture2-concurrency/src/bin/08_dp_waiter.rs for
// play.rust-lang.org: the shared driver from src/lib.rs is inlined as a module.
// The Playground passes no arguments, so this copy defaults to
// 5 philosophers, 200 meals each, and a 1000 us pause between forks.

//! Dining philosophers with a waiter: a semaphore seats at most N-1 at once,
//! so at least one seated philosopher can always get both forks.
//! Rust twin of the sync lesson's 08_dp_waiter.c. The Semaphore is in src/lib.rs.
//!
//! Run: cargo run --release --bin 08_dp_waiter [N=5] [meals=1000] [gap_us=0]
//! Exercise: change `n - 1` to `n`. Does it deadlock now?

use concurrency::Semaphore;

fn main() {
    let (n, meals, gap_us) = concurrency::args();
    let seats = Semaphore::new(n - 1);
    concurrency::run("waiter", n, meals, gap_us, |p, table| {
        let _seat = seats.acquire(); // released when _seat drops, after the forks
        let (left, right) = table.forks_of(p);
        let _first = table.take(p, left);
        table.pause();
        let _second = table.take(p, right);
        table.eat(p);
    }); // drops run in reverse declaration order: _second, _first, then _seat
}

#[allow(dead_code)] // not every example uses every helper
mod concurrency {
    //! Shared pieces for the lecture 2 examples: a counting semaphore built from
    //! a Mutex and a Condvar, and the dining-philosophers driver (the Rust twin of
    //! the sync lesson's dp_common.h).

    use std::sync::atomic::{AtomicU64, AtomicUsize, Ordering};
    use std::sync::{Condvar, Mutex};
    use std::thread;
    use std::time::Duration;

    // ---------------------------------------------------------------------------
    // Semaphore
    // ---------------------------------------------------------------------------

    /// A counting semaphore. The standard library doesn't ship one, which makes it
    /// a good exercise: it is exactly the "predicate + mutex + condvar" pattern
    /// from 01_handoff.c, with the predicate `count > 0`.
    pub struct Semaphore {
        count: Mutex<usize>,
        nonzero: Condvar,
    }

    /// Holding a Permit means you hold one unit of the semaphore. Dropping it
    /// gives the unit back, so you can't forget `sem_post` on an early return.
    pub struct Permit<'a> {
        sem: &'a Semaphore,
    }

    impl Semaphore {
        pub fn new(count: usize) -> Self {
            Semaphore { count: Mutex::new(count), nonzero: Condvar::new() }
        }

        /// sem_wait
        pub fn acquire(&self) -> Permit<'_> {
            let guard = self.count.lock().unwrap();
            // wait_while re-checks the predicate in a loop: the `while`, not `if`,
            // from 03_if_vs_while.c is built in.
            let mut count = self.nonzero.wait_while(guard, |c| *c == 0).unwrap();
            *count -= 1;
            Permit { sem: self }
        }
    }

    impl Drop for Permit<'_> {
        /// sem_post
        fn drop(&mut self) {
            *self.sem.count.lock().unwrap() += 1;
            self.sem.nonzero.notify_one();
        }
    }

    // ---------------------------------------------------------------------------
    // Dining philosophers driver
    // ---------------------------------------------------------------------------

    const THINKING: usize = usize::MAX;

    /// Everything the philosophers share. Each fork is a Mutex around a counter
    /// of how many times it has been used; the lock *is* holding the fork.
    pub struct Table {
        pub n: usize,
        pub forks: Vec<Mutex<u64>>,
        gap: Duration,
        meals_eaten: AtomicU64,
        // For the deadlock report: which fork each philosopher holds / waits for.
        holding: Vec<AtomicUsize>,
        waiting: Vec<AtomicUsize>,
    }

    impl Table {
        /// Philosopher p's left and right fork numbers.
        pub fn forks_of(&self, p: usize) -> (usize, usize) {
            (p, (p + 1) % self.n)
        }

        /// Lock fork `f` for philosopher `p`, recording what happens so the
        /// watchdog can describe a deadlock. Returns the guard: the fork goes
        /// back on the table when the guard is dropped.
        pub fn take(&self, p: usize, f: usize) -> std::sync::MutexGuard<'_, u64> {
            self.waiting[p].store(f, Ordering::Relaxed);
            let mut g = self.forks[f].lock().unwrap();
            self.waiting[p].store(THINKING, Ordering::Relaxed);
            self.holding[p].store(f, Ordering::Relaxed);
            *g += 1;
            g
        }

        /// The pause between picking up the first and second fork.
        pub fn pause(&self) {
            if !self.gap.is_zero() {
                thread::sleep(self.gap);
            }
        }

        /// Called with both forks held.
        pub fn eat(&self, p: usize) {
            self.holding[p].store(THINKING, Ordering::Relaxed);
            self.meals_eaten.fetch_add(1, Ordering::Relaxed);
        }
    }

    /// Parse `[N=5] [meals=1000] [gap_us=0]` like the C versions.
    pub fn args() -> (usize, u64, u64) {
        let a: Vec<String> = std::env::args().collect();
        let get = |i: usize, d: u64| a.get(i).and_then(|s| s.parse().ok()).unwrap_or(d);
        let n = get(1, 5).max(2) as usize;
        (n, get(2, 200), get(3, 1000))
    }

    /// Run `n` philosophers, each eating `meals` times using `dine_once`.
    /// A watchdog thread exits the process with status 2 if no one eats for two
    /// seconds, after printing who holds and who waits for which fork.
    pub fn run<F>(name: &str, n: usize, meals: u64, gap_us: u64, dine_once: F)
    where
        F: Fn(usize, &Table) + Sync,
    {
        let table = Table {
            n,
            forks: (0..n).map(|_| Mutex::new(0)).collect(),
            gap: Duration::from_micros(gap_us),
            meals_eaten: AtomicU64::new(0),
            holding: (0..n).map(|_| AtomicUsize::new(THINKING)).collect(),
            waiting: (0..n).map(|_| AtomicUsize::new(THINKING)).collect(),
        };
        println!("{name}: {n} philosophers, {meals} meals each, gap {gap_us} us");

        // Scoped threads may borrow `table` and `dine_once` from this stack frame:
        // the scope guarantees every thread is joined before they go away.
        thread::scope(|s| {
            for p in 0..n {
                let (table, dine_once) = (&table, &dine_once);
                s.spawn(move || {
                    for _ in 0..meals {
                        dine_once(p, table);
                    }
                });
            }

            // Watchdog.
            let table = &table;
            s.spawn(move || {
                let total = meals * n as u64;
                let (mut last, mut stalled) = (0, Duration::ZERO);
                let tick = Duration::from_millis(50);
                loop {
                    thread::sleep(tick);
                    let now = table.meals_eaten.load(Ordering::Relaxed);
                    if now == total {
                        return;
                    }
                    stalled = if now == last { stalled + tick } else { Duration::ZERO };
                    if stalled >= Duration::from_secs(2) {
                        println!("DEADLOCK after {now} of {total} meals:");
                        for p in 0..n {
                            let h = table.holding[p].load(Ordering::Relaxed);
                            let w = table.waiting[p].load(Ordering::Relaxed);
                            if h != THINKING && w != THINKING {
                                println!("  P{p} holds fork {h}, waiting for fork {w}");
                            } else if w != THINKING {
                                println!("  P{p} waiting for fork {w}");
                            }
                        }
                        std::process::exit(2);
                    }
                    last = now;
                }
            });
        });

        let uses: Vec<u64> = table.forks.iter().map(|f| *f.lock().unwrap()).collect();
        println!(
            "all {} meals eaten, no deadlock. fork uses: {uses:?}",
            table.meals_eaten.load(Ordering::Relaxed)
        );
    }
}
