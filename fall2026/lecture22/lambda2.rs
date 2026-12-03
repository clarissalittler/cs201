fn main(){

    let fact = 5;
    let mul = |x| fact*x; // we're *borrowing* the value of fact here, which i fine

    println!("3 multiplied by {fact} = {}",mul(3));
}
