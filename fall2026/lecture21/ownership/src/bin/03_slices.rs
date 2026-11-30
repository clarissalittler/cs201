//! String vs &str, Vec vs &[T]: owners vs fat-pointer borrows.
//!
//! Run: cargo run --bin 03_slices

use std::mem::size_of;

/// Returns a borrow *into* its argument. The signature says the result
/// lives no longer than `s` does (lifetime elision fills in `'a`):
///     fn first_word<'a>(s: &'a str) -> &'a str
fn first_word(s: &str) -> &str {
    s.split_whitespace().next().unwrap_or("")
}

fn main() {
    // On a 64-bit machine. Compare with what students know from C.
    println!("size_of::<&i32>()     = {:>2}  (a plain pointer)", size_of::<&i32>());
    println!("size_of::<&str>()     = {:>2}  (pointer + length: a fat pointer)", size_of::<&str>());
    println!("size_of::<&[i32]>()   = {:>2}  (pointer + length)", size_of::<&[i32]>());
    println!("size_of::<String>()   = {:>2}  (pointer + length + capacity, owns the heap bytes)", size_of::<String>());
    println!("size_of::<Vec<i32>>() = {:>2}  (same three words)", size_of::<Vec<i32>>());
    println!();

    let owned = String::from("systems programming in rust");
    let literal: &str = "lives in .rodata"; // &'static str: baked into the binary

    let w = first_word(&owned); // &String coerces to &str
    println!("first_word = {w:?}");
    println!("owned starts at {:p}, w starts at {:p}: same bytes, no copy", owned.as_ptr(), w.as_ptr());
    println!("literal at {:p} (compare with a heap address above)", literal.as_ptr());

    // Slicing is pointer arithmetic plus a bounds check.
    let middle = &owned[8..19];
    println!("owned[8..19] = {middle:?}, len {}", middle.len());

    // Same story for arrays: &[T] is a view, not a copy.
    let mut nums = vec![3, 1, 4, 1, 5, 9, 2, 6]; // heap-allocated Vec
    println!("sum of nums[2..5] = {}", sum(&nums[2..5]));
    nums.push(5); // only a Vec can grow; an array can't
    let fixed = [2, 7, 1, 8]; // stack array, same &[i32] view
    println!("sum of nums = {}, sum of fixed = {}", sum(&nums), sum(&fixed));

    // drop(owned); println!("{w}"); // error[E0505]: cannot move out of `owned`
    //                                 // because it is borrowed
}

/// Takes any contiguous run of i32: a Vec, an array, or part of either.
/// The C version needs two parameters: `int sum(const int *a, size_t n)`.
fn sum(xs: &[i32]) -> i32 {
    xs.iter().sum()
}
