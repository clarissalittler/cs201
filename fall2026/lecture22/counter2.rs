use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Arc};
use std::thread;
use std::time::Instant;

const THREADS: u64 = 8;
const ITERS: u64 = 200_000;

fn main() {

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
}
