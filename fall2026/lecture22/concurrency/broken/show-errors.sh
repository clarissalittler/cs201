#!/bin/sh
# Compile each broken example and show the compiler's explanation.
# Every one of these is supposed to FAIL. Usage: sh show-errors.sh [file.rs ...]
cd "$(dirname "$0")" || exit 1
out=$(mktemp -d)
files=${*:-b*.rs c*.rs}
for f in $files; do
    [ -f "$f" ] || continue
    echo "=================== $f"
    if rustc --edition 2021 --out-dir "$out" "$f" 2>&1; then
        echo "!!! $f compiled, but it was meant to fail"
    fi
done
rm -rf "$out"
