//! Errors as values: Result and `?`. Pair with ../04_errno_sum.c.
//!
//! Run: cargo run --bin 05_result -- ../numbers.txt
//!      cargo run --bin 05_result -- ../bad-numbers.txt
//!      cargo run --bin 05_result -- no-such-file.txt

use std::fmt;
use std::fs;
use std::io;
use std::num::ParseIntError;
use std::process::ExitCode;

/// Everything that can go wrong, as one type. Compare with C, where the
/// failure is a -1 return plus errno plus an out-parameter for the line.
#[derive(Debug)]
enum SumError {
    Io(io::Error),
    BadLine { line: usize, source: ParseIntError },
}

impl fmt::Display for SumError {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        match self {
            SumError::Io(e) => write!(f, "{e}"),
            SumError::BadLine { line, source } => write!(f, "line {line}: {source}"),
        }
    }
}

/// Lets `?` turn an io::Error into a SumError automatically.
impl From<io::Error> for SumError {
    fn from(e: io::Error) -> Self {
        SumError::Io(e)
    }
}

fn sum_file(path: &str) -> Result<i64, SumError> {
    let text = fs::read_to_string(path)?; // on Err: convert with From, return early
    let mut total = 0;
    for (i, line) in text.lines().enumerate() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let n: i64 = line
            .parse()
            .map_err(|source| SumError::BadLine { line: i + 1, source })?;
        total += n;
    }
    Ok(total)
}

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().collect();
    if args.len() != 2 {
        eprintln!("usage: {} FILE", args[0]);
        return ExitCode::from(2);
    }
    // You cannot get at the i64 without deciding what to do about the error.
    match sum_file(&args[1]) {
        Ok(total) => {
            println!("total = {total}");
            ExitCode::SUCCESS
        }
        Err(e) => {
            eprintln!("{}: {e}", args[1]);
            ExitCode::FAILURE
        }
    }
}
