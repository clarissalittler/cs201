//! Threads: spawn, move closures, join. Compare with pthread_create's
//! `void *(*)(void *)` and the struct you malloc to pass arguments.
//!
//! Run: cargo run --bin 01_spawn

use std::thread;

fn main() {
    let names = vec!["ada", "grace", "barbara", "frances"];
    let mut handles = Vec::new();

    for (i, name) in names.into_iter().enumerate() {
        // `move` transfers ownership of i and name into the thread. Without
        // it, the closure would borrow them, and the compiler can't prove the
        // thread finishes before this loop iteration's variables die.
        let h = thread::spawn(move || {
            let len = name.len();
            println!("thread {i} ({name}) running on {:?}", thread::current().id());
            len * 10 // the thread's return value: no void* cast
        });
        handles.push(h);
    }

    // join() hands back the closure's return value, typed.
    let total: usize = handles.into_iter().map(|h| h.join().unwrap()).sum();
    println!("total = {total}");
}
