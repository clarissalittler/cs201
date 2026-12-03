fn main() {

    let vec : Vec<i32> = vec![1,2,3,4,5];

    let mut accum = 0;
    for x in vec.iter() {
	accum += x;
    }
    println!("{accum}");
}
