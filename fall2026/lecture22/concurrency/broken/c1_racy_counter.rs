// Does not compile, on purpose: the classic racy counter.
// In C, `counter++` from several threads compiles and quietly loses updates.
use std::thread;

fn main() {
    let mut counter = 0;
    let mut handles = Vec::new();
    for _ in 0..8 {
        handles.push(thread::spawn(|| {
            for _ in 0..1000 {
                counter += 1;   // a thread may outlive `counter`, and 8 threads can't all have &mut
            }
        }));
    }
    for h in handles {
        h.join().unwrap();
    }
    println!("{counter}");
}
