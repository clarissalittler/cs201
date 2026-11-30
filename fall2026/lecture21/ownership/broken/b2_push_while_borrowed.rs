// Does not compile, on purpose. The Rust form of 02_dangling_realloc.c.
fn main() {
    let mut v = vec![1];
    let first = &v[0];      // shared borrow into the buffer
    for i in 2..=1000 {
        v.push(i);          // needs &mut v, and might realloc
    }
    println!("{first}");    // the shared borrow is still live here
}
