//! Dining philosophers, naive: left fork, then right fork. CAN DEADLOCK.
//! Rust twin of the sync lesson's 06_dp_naive.c.
//!
//! The point: this compiles without a single warning. Rust rules out data
//! races, not deadlocks. All four Coffman conditions still hold.
//!
//! Run: cargo run --release --bin 06_dp_naive [N=5] [meals=1000] [gap_us=0]

fn main() {
    let (n, meals, gap_us) = concurrency::args();
    concurrency::run("naive", n, meals, gap_us, |p, table| {
        let (left, right) = table.forks_of(p);
        let _first = table.take(p, left);
        table.pause();
        let _second = table.take(p, right);
        table.eat(p);
    }); // put_down is automatic: both guards drop here, in reverse order
}
