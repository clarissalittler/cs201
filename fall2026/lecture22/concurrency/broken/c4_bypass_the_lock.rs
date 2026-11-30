// Does not compile, on purpose: the data is inside the Mutex, so there is no
// way to reach it without locking. In C the mutex and the data it protects
// are separate variables, and the pairing lives only in a comment.
use std::sync::Mutex;

fn main() {
    let balance = Mutex::new(100);
    let b: i32 = balance + 10;   // no Add for Mutex<i32>: you have to lock() first
    println!("{b}");
}
