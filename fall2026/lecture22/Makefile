# Everything here is Rust and needs cargo (not installed on the lab machines).

all:
	cd concurrency && cargo build --release

# Each broken example should fail to compile; this prints why.
errors:
	sh concurrency/broken/show-errors.sh

clean:
	-cd concurrency && cargo clean

.PHONY: all errors clean
