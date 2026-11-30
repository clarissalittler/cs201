//! Scoped threads: split an array across threads and let each one *borrow*
//! its chunk. No Arc, no copying, no malloc'd argument structs.
//!
//! In C you'd pass each thread a struct { const long *base; size_t n; } and
//! promise yourself the array outlives the threads. Here the scope proves it.
//!
//! Run: cargo run --release --bin 09_scoped_sum [threads=4]

use std::thread;

fn main() {
    let threads: usize = std::env::args().nth(1).and_then(|s| s.parse().ok()).unwrap_or(4).max(1);
    let data: Vec<u64> = (1..=10_000_000).collect();
    let chunk = data.len().div_ceil(threads);

    let mut partials = vec![0u64; threads];
    thread::scope(|s| {
        // chunks() hands out &[u64] views; iter_mut() hands out &mut u64 slots.
        // Each thread gets a disjoint &mut, so the borrow checker is happy.
        for (part, slot) in data.chunks(chunk).zip(partials.iter_mut()) {
            s.spawn(move || {
                *slot = part.iter().sum();
            });
        }
    }); // every thread is joined here, before `data` could be dropped

    let total: u64 = partials.iter().sum();
    let n = data.len() as u64;
    println!("partials = {partials:?}");
    println!("total = {total}, expected {}", n * (n + 1) / 2);
}
