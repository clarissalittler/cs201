use std::sync::{Arc, Condvar, Mutex};
use std::thread;
use std::time::Duration;

const N: usize = 5; // philosophers, and forks
const MEALS: u32 = 3; // meals each

struct Semaphore {
    count: Mutex<usize>,
    nonzero: Condvar,
}

impl Semaphore {
    fn new(count: usize) -> Self {
        Semaphore { count: Mutex::new(count), nonzero: Condvar::new() }
    }

    fn acquire(&self) {
        let guard = self.count.lock().unwrap();
        let mut count = self.nonzero.wait_while(guard, |c| *c == 0).unwrap();
        *count -= 1;
    }

    fn release(&self) {
        *self.count.lock().unwrap() += 1;
        self.nonzero.notify_one();
    }
}

fn main() {
    let forks: Arc<Vec<Mutex<u32>>> = Arc::new((0..N).map(|_| Mutex::new(0)).collect());
    let seats = Arc::new(Semaphore::new(N - 1));

    let mut handles = Vec::new();
    for p in 0..N {
        let forks = Arc::clone(&forks);
        let seats = Arc::clone(&seats);
        handles.push(thread::spawn(move || {
            let left = p;
            let right = (p + 1) % N;
            let (first, second) = (left, right);

            for meal in 1..=MEALS {
                seats.acquire();
                println!("P{p} sits down");

                let mut a = forks[first].lock().unwrap();
                println!("P{p} has fork {first}");

                thread::sleep(Duration::from_millis(100));

                let mut b = forks[second].lock().unwrap();
                println!("P{p} has fork {second} too, eating meal {meal}");
                *a += 1;
                *b += 1;
                thread::sleep(Duration::from_millis(50));

                drop(b);
                drop(a);
                seats.release();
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
