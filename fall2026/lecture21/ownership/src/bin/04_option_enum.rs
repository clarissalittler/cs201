//! Enums are tagged unions the compiler checks; Option replaces NULL.
//!
//! Run: cargo run --bin 04_option_enum

use std::mem::size_of;

/// In C: struct { enum { CIRCLE, RECT, TRI } tag; union { ... } u; }
/// and nothing stops you reading u.rect when tag == CIRCLE.
#[derive(Debug)]
enum Shape {
    Circle { r: f64 },
    Rect { w: f64, h: f64 },
    Triangle { a: f64, b: f64, c: f64 },
}

fn area(s: &Shape) -> f64 {
    // match must be exhaustive: delete an arm and it does not compile.
    match s {
        Shape::Circle { r } => std::f64::consts::PI * r * r,
        Shape::Rect { w, h } => w * h,
        Shape::Triangle { a, b, c } => {
            let p = (a + b + c) / 2.0; // Heron's formula
            (p * (p - a) * (p - b) * (p - c)).sqrt()
        }
    }
}

/// In C: `int find(const int *a, size_t n, int x)` returning -1 for "not found".
/// Here "not found" is a different type of answer, not a magic number.
fn find(xs: &[i32], x: i32) -> Option<usize> {
    for (i, &y) in xs.iter().enumerate() {
        if y == x {
            return Some(i);
        }
    }
    None
}

fn main() {
    let shapes = [
        Shape::Circle { r: 1.0 },
        Shape::Rect { w: 2.0, h: 3.0 },
        Shape::Triangle { a: 3.0, b: 4.0, c: 5.0 },
    ];
    for s in &shapes {
        println!("{s:?} has area {:.3}", area(s));
    }

    let xs = [10, 20, 30];
    for target in [20, 99] {
        match find(&xs, target) {
            Some(i) => println!("found {target} at index {i}"),
            None => println!("{target} not found"),
        }
    }

    // You cannot use an Option<usize> as a usize by accident:
    // let i: usize = find(&xs, 20); // error[E0308]: mismatched types
    let i = find(&xs, 20).unwrap_or(0); // say what you want in the None case
    println!("index or 0: {i}");

    // The systems payoff: Option<&T> uses the null pointer as None,
    // so it is exactly one machine word, like a C pointer that might be NULL.
    println!();
    println!("size_of::<&i32>()             = {:>2}", size_of::<&i32>());
    println!("size_of::<Option<&i32>>()     = {:>2}  (None is stored as address 0)", size_of::<Option<&i32>>());
    println!("size_of::<Box<i32>>()         = {:>2}", size_of::<Box<i32>>());
    println!("size_of::<Option<Box<i32>>>() = {:>2}", size_of::<Option<Box<i32>>>());
    println!("size_of::<Option<u64>>()      = {:>2}  (no spare bit pattern, so a tag is added)", size_of::<Option<u64>>());
    println!("size_of::<Shape>()            = {:>2}  (largest variant, 3 f64s, plus a tag)", size_of::<Shape>());
}
