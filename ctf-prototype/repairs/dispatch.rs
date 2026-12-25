// Keep the three functions public. The recovery desk owns its printed tags.
pub fn archive(name: String) -> (String, usize) {
    let saved = name;
    let bytes = name.len();
    (saved, bytes)
}

pub fn stamp(name: &mut String) -> usize {
    let old = name.as_str();
    name.push_str(" OK");
    old.len()
}

pub fn tag(route: &str) -> &str {
    let label = format!("Cedar/{route}");
    &label
}
