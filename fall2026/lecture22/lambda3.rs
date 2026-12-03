fn mul_maker(fact : i32) -> impl Fn(i32) -> i32 {
    move |x| fact * x 
}

fn main(){
    let mul = mul_maker(5);
    println!("3 multplied by 5 = {}", mul(3));
}
