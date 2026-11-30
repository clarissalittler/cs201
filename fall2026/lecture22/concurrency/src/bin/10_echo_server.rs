//! Thread-per-connection TCP echo server: the sockets unit, in Rust.
//! socket/bind/listen is TcpListener::bind, accept is incoming(), and the
//! fd is closed when the TcpStream is dropped.
//!
//! Run:  cargo run --bin 10_echo_server [port=8080]
//! Then, in other terminals: nc localhost 8080

use std::io::{self, BufRead, BufReader, Write};
use std::net::{TcpListener, TcpStream};
use std::thread;

fn handle(stream: TcpStream) -> io::Result<()> {
    let peer = stream.peer_addr()?;
    println!("{peer} connected");
    let mut writer = stream.try_clone()?; // dup(2) on the same socket
    let reader = BufReader::new(stream);
    for line in reader.lines() {
        let line = line?; // a read error ends this connection, not the server
        writeln!(writer, "{line}")?;
    }
    println!("{peer} disconnected");
    Ok(())
} // both halves dropped here: close(2)

fn main() -> io::Result<()> {
    let port = std::env::args().nth(1).unwrap_or_else(|| "8080".to_string());
    let listener = TcpListener::bind(format!("0.0.0.0:{port}"))?; // sets SO_REUSEADDR on Unix
    println!("listening on port {port}");
    for stream in listener.incoming() {
        let stream = stream?;
        thread::spawn(move || {
            if let Err(e) = handle(stream) {
                eprintln!("connection error: {e}");
            }
        });
    }
    Ok(())
}
