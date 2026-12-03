fn summer(s : &[i32]) -> i32 {
    let mut accum = 0;
    for x in s.iter() {
	accum += x;
    }
    
    accum
}

fn main(){

    let v = vec![1,2,3,4,5];
    let a : [i32;5] = [1,2,3,4,5];

    println!("{}",summer(&v));
    println!("{}",summer(&a));
}
