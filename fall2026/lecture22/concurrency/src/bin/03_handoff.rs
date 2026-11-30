//! The smallest correct condvar program. Rust twin of the sync lesson's 01_handoff.c.
//!
//! In C the predicate (`ready`), the value, the mutex and the condvar are four
//! separate globals, and nothing ties them together. Here the predicate and
//! the value live inside the Mutex, so you cannot read them without locking,
//! and Condvar::wait needs the guard, so you cannot wait without holding it.
//!
//! Run: cargo run --bin 03_handoff

use std::sync::{Arc, Condvar, Mutex};
use std::thread;
use std::time::Duration;

fn main() {
    // None = "not ready yet" (the predicate), Some(v) = the handed-off value.
    let pair = Arc::new((Mutex::new(None::<i32>), Condvar::new()));

    let worker = {
        let pair = Arc::clone(&pair);
        thread::spawn(move || {
            let (lock, cvar) = &*pair;
            println!("worker: waiting");
            let guard = lock.lock().unwrap();
            // Equivalent to: while (!ready) pthread_cond_wait(&cv, &m);
            let guard = cvar.wait_while(guard, |slot| slot.is_none()).unwrap();
            println!("worker: got {}", guard.unwrap());
        })
    };

    thread::sleep(Duration::from_millis(500)); // make the worker really wait
    {
        let (lock, cvar) = &*pair;
        *lock.lock().unwrap() = Some(42); // set the predicate under the lock
        println!("main: signalling");
        cvar.notify_one();
    } // guard already dropped: unlock happened at the end of the statement above

    worker.join().unwrap();
}
