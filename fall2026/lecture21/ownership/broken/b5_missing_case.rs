// Does not compile, on purpose: a match that forgets a variant.
// The C switch on a tag compiles fine and falls through to whatever comes next.
enum Shape {
    Circle(f64),
    Rect(f64, f64),
    Triangle(f64, f64, f64),
}

fn area(s: &Shape) -> f64 {
    match s {
        Shape::Circle(r) => 3.14159 * r * r,
        Shape::Rect(w, h) => w * h,
    }
}

fn main() {
    println!("{}", area(&Shape::Triangle(3.0, 4.0, 5.0)));
}
