use std::io;

// this is a really straightforward example of a program that echoes from input to output
// we make a buffer with String::new() but we need to declare that the variable is mutable
// 
fn main() {
    let mut input = String::new();
    println!("Enter something, will ya?");
    io::stdin()
        .read_line(&mut input);
    println!("You said: {}",input.trim());
}
