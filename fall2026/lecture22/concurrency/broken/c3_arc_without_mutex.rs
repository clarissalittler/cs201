// Does not compile, on purpose: Arc gives shared ownership, and shared means
// read-only. To mutate through it you need a lock (Arc<Mutex<Vec<i32>>>).
use std::sync::Arc;
use std::thread;

fn main() {
    let v = Arc::new(vec![1, 2, 3]);
    let v2 = Arc::clone(&v);
    let h = thread::spawn(move || {
        v2.push(4);
    });
    h.join().unwrap();
    println!("{:?}", v);
}
