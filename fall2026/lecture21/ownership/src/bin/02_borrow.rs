//! Borrowing: shared XOR mutable. Pair with 02_dangling_realloc.c
//! and broken/b2_push_while_borrowed.rs.
//!
//! Run: cargo run --bin 02_borrow

/// A shared borrow: read-only access, the caller keeps ownership.
/// In C this would be `size_t count_vowels(const char *s)`.
/// (03_slices shows why `&str` is the better parameter type.)
#[allow(clippy::ptr_arg)]
fn count_vowels(s: &String) -> usize {
    s.chars().filter(|c| "aeiouAEIOU".contains(*c)).count()
}

/// A mutable borrow: exclusive access for the duration of the call.
/// In C: `void shout(char *s)`, but here nobody else can be looking.
fn shout(s: &mut String) {
    s.make_ascii_uppercase();
    s.push('!');
}

fn main() {
    let mut s = String::from("borrow checker");
    println!("{} vowels in {s:?}", count_vowels(&s));
    shout(&mut s);
    println!("after shout: {s:?}");

    // Many shared borrows at once are fine.
    let r1 = &s;
    let r2 = &s;
    println!("r1 = {r1}, r2 = {r2}");
    // r1 and r2 are never used again, so their borrows end here
    // ("non-lexical lifetimes"), and a mutable borrow is allowed again:
    let r3 = &mut s;
    r3.push('?');
    println!("r3 = {r3}");

    // The realloc bug from the C file, written the way Rust lets you write it.
    let mut v = vec![1];
    let first = v[0]; // copy the i32 out instead of keeping a pointer in
    for i in 2..=1000 {
        v.push(i); // may realloc; nothing points into the old buffer
    }
    println!("v[0] = {}, first = {first}, len = {}, cap = {}", v[0], v.len(), v.capacity());

    // Watch the buffer move: the address changes as capacity doubles.
    // (The small `neighbors` allocations sit right after the buffer so malloc
    // can't just grow it in place, the same trick as the C file.)
    let mut w: Vec<i32> = Vec::new();
    let mut neighbors = Vec::new();
    let mut last = std::ptr::null();
    for i in 0..100 {
        w.push(i);
        if w.as_ptr() != last {
            println!("  len {:>3}: buffer at {:p}, capacity {}", w.len(), w.as_ptr(), w.capacity());
            last = w.as_ptr();
            neighbors.push(vec![0u8; w.capacity() * 4 + 1]);
        }
    }
}
