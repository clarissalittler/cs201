// Does not compile, on purpose. The Rust form of 03_return_local.c.
// With no inputs to borrow from, the only lifetime the result could have is
// 'static ("valid for the whole program"), and a local isn't.
fn make_answer() -> &'static i32 {
    let answer = 42;
    &answer                 // a reference to a local that is about to die
}

fn main() {
    println!("{}", make_answer());
}
