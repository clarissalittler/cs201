//! Ownership and moves. Pair with 01_double_free.c.
//!
//! Run: cargo run --bin 01_move

/// A value that announces when it is freed, so students can watch drops happen.
struct Noisy(&'static str);

impl Drop for Noisy {
    fn drop(&mut self) {
        println!("  drop({})", self.0); // Rust's "free", called exactly once
    }
}

fn take(n: Noisy) {
    println!("  take() now owns {}", n.0);
} // n goes out of scope here, so it is dropped here

fn main() {
    println!("1. A move transfers ownership; the old name is dead.");
    let s1 = String::from("hello");
    let s2 = s1; // copies (ptr, len, cap) on the stack; heap bytes stay put
    // println!("{s1}"); // error[E0382]: borrow of moved value: `s1`
    println!("  s2 = {s2}");

    println!("2. clone() is the explicit deep copy (a new malloc + memcpy).");
    let s3 = s2.clone();
    println!("  s2 = {s2}, s3 = {s3}");

    println!("3. Plain-old-data types are Copy: assignment really copies.");
    let x = 5;
    let y = x;
    println!("  x = {x}, y = {y}");

    println!("4. Watch the drops.");
    {
        let a = Noisy("a");
        let _b = Noisy("b");
        take(a); // ownership moves into take(); it is freed inside take()
        println!("  back in main, end of block next");
    } // _b dropped here; a is NOT dropped again: there is no double free

    println!("5. Returning a value moves ownership back out.");
    let c = make();
    println!("  main owns {}", c.0);
    println!("done");
} // c dropped here

fn make() -> Noisy {
    Noisy("c")
}
