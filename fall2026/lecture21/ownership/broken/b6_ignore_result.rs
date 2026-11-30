// Does not compile, on purpose: using a Result as if it were the number.
// In C, atoi("thirty") quietly returns 0.
fn main() {
    let n: i32 = "thirty".parse();  // parse() returns Result<i32, ParseIntError>
    println!("{}", n + 1);
}
