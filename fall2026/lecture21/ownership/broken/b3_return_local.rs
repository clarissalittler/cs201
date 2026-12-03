fn make_answer() -> &i32 {
    let answer = 42;
    &answer                 // a reference to a local that is about to die
}

fn main() {
    println!("{}", make_answer());
}
