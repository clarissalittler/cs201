// Does not compile, on purpose. The Rust form of 01_double_free.c.
fn main() {
    let s1 = String::from("hello");
    let s2 = s1;            // ownership moves to s2
    println!("{s1} {s2}");  // error: s1 was moved
}
