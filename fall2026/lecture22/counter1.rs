use std::sync::{Arc, Mutex};
use std::thread;
use std::time::Instant;

const THREADS: u64 = 8;
const ITERS: u64 = 200_000;

fn main() {
    let start = Instant::now();
    let counter = Arc::new(Mutex::new(0u64));
    let handles: Vec<_> = (0..THREADS).map(|_| {
            let counter = Arc::clone(&counter); 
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
}
