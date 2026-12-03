// rust concurrency is easy but it can't statically detect deadlocks
// the bad solution to the dining philosophers problems

use std::sync::{Arc, Mutex};
use std::thread;
use std::time::Duration;

const N: usize = 5; // philosophers, and forks
const MEALS: u32 = 3; // meals each

fn main() {
    let forks: Arc<Vec<Mutex<u32>>> = Arc::new((0..N).map(|_| Mutex::new(0)).collect());

    let mut handles = Vec::new();
    for p in 0..N {
        let forks = Arc::clone(&forks);
        handles.push(thread::spawn(move || {
            let left = p;
            let right = (p + 1) % N;
            let (first, second) = (left, right);

            for meal in 1..=MEALS {
                let mut a = forks[first].lock().unwrap();
                println!("P{p} has fork {first}");

                thread::sleep(Duration::from_millis(100));

                let mut b = forks[second].lock().unwrap();
                println!("P{p} has fork {second} too, eating meal {meal}");
                *a += 1;
                *b += 1;
                thread::sleep(Duration::from_millis(50));

            }
            println!("P{p} is full");
        }));
    }

    for h in handles {
        h.join().unwrap();
    }

    let uses: Vec<u32> = forks.iter().map(|f| *f.lock().unwrap()).collect();
    println!("everyone ate. fork uses: {uses:?}");
}
