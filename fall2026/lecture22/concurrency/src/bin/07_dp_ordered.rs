//! Dining philosophers, resource ordering: always take the lower-numbered fork
//! first. Breaks circular wait. Rust twin of the sync lesson's 07_dp_ordered.c.
//!
//! Run: cargo run --release --bin 07_dp_ordered [N=5] [meals=1000] [gap_us=0]
//! Then: diff src/bin/06_dp_naive.rs src/bin/07_dp_ordered.rs

fn main() {
    let (n, meals, gap_us) = concurrency::args();
    concurrency::run("ordered", n, meals, gap_us, |p, table| {
        let (left, right) = table.forks_of(p);
        let (lo, hi) = (left.min(right), left.max(right));
        let _first = table.take(p, lo);
        table.pause();
        let _second = table.take(p, hi);
        table.eat(p);
    });
}
