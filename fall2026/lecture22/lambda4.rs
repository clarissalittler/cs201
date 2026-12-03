// higher order functions
// personally this is where I find the borrowing and reference system much more of a pain in the rear


fn my_map<T>(s : &mut [T], mut f : impl FnMut(&T) -> T){
    for x in s.iter_mut() {
	*x = f(x);
    }
}


fn my_map_new<T, U>(s : &[T], mut f : impl FnMut(&T) -> U) -> Vec<U> {
    let mut out = Vec::with_capacity(s.len());
    for x in s.iter() {
	out.push(f(x));
    }
    out
}

fn main(){
    let mut arr : [i32;5] = [1,2,3,4,5];
    let sq = | x : &i32 | x*x;

    let squares = arr.map(|x| sq(&x));
    println!("{squares:?}");

    let strs = my_map_new(&arr, |x| format!("<{x}>"));
    println!("{strs:?}");
    println!("{arr:?}");

    my_map(&mut arr,sq);
    
    for x in arr.iter(){
	println!("{x}");
    }
    
}
