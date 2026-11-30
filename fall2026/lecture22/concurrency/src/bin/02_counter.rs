//! A shared counter, three ways. The racy C version (counter++ from many
//! threads) does not compile in Rust: see broken/c1_racy_counter.rs.
//!
//! Run: cargo run --release --bin 02_counter

use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Arc, Mutex};
use std::thread;
use std::time::Instant;

const THREADS: u64 = 8;
const ITERS: u64 = 200_000;

fn main() {
    // 1. Arc<Mutex<u64>>: Arc = shared ownership across threads (an atomic
    //    reference count), Mutex = the data lives *inside* the lock.
    let start = Instant::now();
    let counter = Arc::new(Mutex::new(0u64));
    let handles: Vec<_> = (0..THREADS)
        .map(|_| {
            let counter = Arc::clone(&counter); // one more owner, refcount + 1
            thread::spawn(move || {
                for _ in 0..ITERS {
                    *counter.lock().unwrap() += 1; // guard unlocks at end of statement
                }
            })
        })
        .collect();
    for h in handles {
        h.join().unwrap();
    }
    println!("Arc<Mutex<u64>>: {} in {:?}", *counter.lock().unwrap(), start.elapsed());

    // 2. An atomic: one `lock xadd` instruction per increment, no mutex.
    let start = Instant::now();
    let atomic = Arc::new(AtomicU64::new(0));
    let handles: Vec<_> = (0..THREADS)
        .map(|_| {
            let atomic = Arc::clone(&atomic);
            thread::spawn(move || {
                for _ in 0..ITERS {
                    atomic.fetch_add(1, Ordering::Relaxed);
                }
            })
        })
        .collect();
    for h in handles {
        h.join().unwrap();
    }
    println!("AtomicU64:       {} in {:?}", atomic.load(Ordering::Relaxed), start.elapsed());

    // 3. Don't share at all: each thread counts locally, return the result.
    //    (In --release the optimizer turns this loop into a constant, which is
    //    part of the lesson: uncontended local work is nearly free.)
    let start = Instant::now();
    let total: u64 = (0..THREADS)
        .map(|_| thread::spawn(|| (0..ITERS).fold(0u64, |acc, _| acc + 1)))
        .collect::<Vec<_>>()
        .into_iter()
        .map(|h| h.join().unwrap())
        .sum();
    println!("no sharing:      {total} in {:?}", start.elapsed());
    println!("expected:        {}", THREADS * ITERS);
}
