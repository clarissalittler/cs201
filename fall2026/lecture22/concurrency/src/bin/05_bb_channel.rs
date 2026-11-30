//! The same bounded buffer, from the standard library: a bounded channel.
//! Compare with 04_bb_condvar.rs and the sync lesson's 05_bb_sem.c.
//!
//! No poison pills: when every Sender has been dropped, recv() returns Err,
//! so "the producers are done" is expressed through ownership.
//!
//! Run: cargo run --release --bin 05_bb_channel [producers=3] [consumers=2] [capacity=8]

use std::sync::mpsc;
use std::sync::{Arc, Mutex};
use std::thread;

const ITEMS_PER_PRODUCER: u64 = 100_000;

fn arg(i: usize, default: usize) -> usize {
    std::env::args().nth(i).and_then(|s| s.parse().ok()).unwrap_or(default).max(1)
}

fn main() {
    let (producers, consumers, capacity) = (arg(1, 3), arg(2, 2), arg(3, 8));

    // sync_channel(k): send() blocks when k items are waiting. That is the
    // empty_slots semaphore; recv() blocking on empty is full_slots.
    let (tx, rx) = mpsc::sync_channel::<u64>(capacity);

    // mpsc = multi-producer, single-consumer: Sender is Clone, Receiver is not.
    // To have several consumers, share the one Receiver behind a Mutex.
    let rx = Arc::new(Mutex::new(rx));

    let consumer_handles: Vec<_> = (0..consumers)
        .map(|_| {
            let rx = Arc::clone(&rx);
            thread::spawn(move || {
                let mut sum = 0u64;
                loop {
                    // Lock only long enough to take one item.
                    let next = rx.lock().unwrap().recv();
                    match next {
                        Ok(v) => sum += v,
                        Err(_) => return sum, // all senders gone and queue drained
                    }
                }
            })
        })
        .collect();

    for p in 0..producers as u64 {
        let tx = tx.clone(); // each producer owns a Sender
        thread::spawn(move || {
            for i in 0..ITEMS_PER_PRODUCER {
                tx.send(p * ITEMS_PER_PRODUCER + i).unwrap();
            }
        }); // tx dropped when the thread ends
    }
    drop(tx); // main's own Sender. Comment this out and the consumers never finish: why?

    let got: u64 = consumer_handles.into_iter().map(|h| h.join().unwrap()).sum();
    let n = producers as u64 * ITEMS_PER_PRODUCER;
    let expected = n * (n - 1) / 2;
    println!(
        "{producers} producers, {consumers} consumers, capacity {capacity}: expected sum {expected}, got {got}: {}",
        if got == expected { "OK" } else { "WRONG" }
    );
}
