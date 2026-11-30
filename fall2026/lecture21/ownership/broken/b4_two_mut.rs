// Does not compile, on purpose: two live mutable borrows of one value.
// This is the aliasing that makes `memcpy` on overlapping buffers undefined in C.
fn main() {
    let mut s = String::from("abc");
    let a = &mut s;
    let b = &mut s;         // second &mut while `a` is still in use
    a.push('x');
    b.push('y');
    println!("{s}");
}
