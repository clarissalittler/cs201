//! Bounded buffer: one Mutex, two Condvars, poison pills.
//! Rust twin of the sync lesson's 04_bb_condvar.c.
//!
//! Run: cargo run --release --bin 04_bb_condvar [producers=3] [consumers=2] [capacity=8]

use std::collections::VecDeque;
use std::sync::{Condvar, Mutex};
use std::thread;

const ITEMS_PER_PRODUCER: u64 = 100_000;

struct Buffer {
    queue: Mutex<VecDeque<Option<u64>>>, // None is the poison pill
    capacity: usize,
    not_full: Condvar,
    not_empty: Condvar,
}

impl Buffer {
    fn put(&self, item: Option<u64>) -> bool {
        let q = self.queue.lock().unwrap();
        let waited = q.len() == self.capacity;
        let mut q = self.not_full.wait_while(q, |q| q.len() == self.capacity).unwrap();
        q.push_back(item);
        self.not_empty.notify_one();
        waited
    }

    fn get(&self) -> (Option<u64>, bool) {
        let q = self.queue.lock().unwrap();
        let waited = q.is_empty();
        let mut q = self.not_empty.wait_while(q, |q| q.is_empty()).unwrap();
        let item = q.pop_front().unwrap(); // can't be empty: we just waited for that
        self.not_full.notify_one();
        (item, waited)
    }
}

fn arg(i: usize, default: usize) -> usize {
    std::env::args().nth(i).and_then(|s| s.parse().ok()).unwrap_or(default).max(1)
}

fn main() {
    let (producers, consumers, capacity) = (arg(1, 3), arg(2, 2), arg(3, 8));
    let buf = Buffer {
        queue: Mutex::new(VecDeque::with_capacity(capacity)),
        capacity,
        not_full: Condvar::new(),
        not_empty: Condvar::new(),
    };

    // thread::scope lets every thread borrow `buf` from main's stack frame.
    let (sums, producer_waits) = thread::scope(|s| {
        let consumer_handles: Vec<_> = (0..consumers)
            .map(|_| {
                s.spawn(|| {
                    let (mut sum, mut waits) = (0u64, 0u64);
                    loop {
                        let (item, waited) = buf.get();
                        waits += waited as u64;
                        match item {
                            Some(v) => sum += v,
                            None => return (sum, waits),
                        }
                    }
                })
            })
            .collect();

        let producer_handles: Vec<_> = (0..producers as u64)
            .map(|p| {
                let buf = &buf;
                s.spawn(move || {
                    let mut waits = 0u64;
                    for i in 0..ITEMS_PER_PRODUCER {
                        waits += buf.put(Some(p * ITEMS_PER_PRODUCER + i)) as u64;
                    }
                    waits
                })
            })
            .collect();

        let producer_waits: u64 = producer_handles.into_iter().map(|h| h.join().unwrap()).sum();
        for _ in 0..consumers {
            buf.put(None); // one pill per consumer
        }
        let sums: Vec<(u64, u64)> = consumer_handles.into_iter().map(|h| h.join().unwrap()).collect();
        (sums, producer_waits)
    });

    let n = producers as u64 * ITEMS_PER_PRODUCER;
    let expected = n * (n - 1) / 2;
    let got: u64 = sums.iter().map(|(s, _)| s).sum();
    let consumer_waits: u64 = sums.iter().map(|(_, w)| w).sum();
    println!(
        "{producers} producers, {consumers} consumers, capacity {capacity}: expected sum {expected}, got {got}: {}",
        if got == expected { "OK" } else { "WRONG" }
    );
    println!("producers waited {producer_waits} times, consumers waited {consumer_waits} times");
}
