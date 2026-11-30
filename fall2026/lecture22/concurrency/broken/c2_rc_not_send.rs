// Does not compile, on purpose: Rc's reference count is not atomic, so Rc is
// not Send. Sharing it across threads would race on the count itself.
// Fix: Arc (atomic reference count).
use std::rc::Rc;
use std::thread;

fn main() {
    let shared = Rc::new(vec![1, 2, 3]);
    let copy = Rc::clone(&shared);
    let h = thread::spawn(move || {
        println!("{:?}", copy);
    });
    h.join().unwrap();
}
