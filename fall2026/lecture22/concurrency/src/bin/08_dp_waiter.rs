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
