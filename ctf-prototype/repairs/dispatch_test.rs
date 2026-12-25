#![forbid(unsafe_code)]
#[path = "../work/dispatch.rs"]
mod dispatch;

fn main() {
    for route in ["41", "North", "", "SapIN-Δ"] {
        let mut input = String::from(route);
        let original = input.clone();
        let address = original.as_ptr();
        let (saved, count) = dispatch::archive(original);
        assert_eq!(saved.as_ptr(), address, "return the original allocation");
        assert_eq!(saved, route);
        assert_eq!(count, route.len(), "archive must count bytes for {route:?}");
        assert_eq!(dispatch::stamp(&mut input), route.len(),
                   "stamp must return the byte count before appending");
        assert_eq!(input, format!("{route} OK"), "stamp must append exactly one space and OK");
        let owned: String = dispatch::tag(&input);
        drop(input);
        assert_eq!(owned, format!("Cedar/{route} OK"), "tag must keep the complete stamped route");
    }
    println!("All station tests passed.");
}
