"""Exercise the student breakpoints. Requires permission to debug child processes."""
import os
from pathlib import Path
import subprocess
import tempfile


def trace(binary, *commands):
    cmd = ["gdb", "-nx", "-batch", "-x", ".gdbinit", str(Path(binary))]
    for command in commands:
        cmd.extend(["-ex", command])
    result = subprocess.run(cmd, env=dict(os.environ, DEBUGINFOD_URLS=""),
                            capture_output=True, text=True, timeout=15)
    if result.returncode or "verified=1" not in result.stdout:
        raise SystemExit(result.stdout + result.stderr)
    print(f"{binary} breakpoints passed")


trace("level0_syscall", "break *send_banner", "break *sign_off", "run",
      'set $ok = ($rax == 1 && $rdi == 1 && $rdx > 0)',
      "info registers rax rdi rsi rdx", "x/8cb $rsi", "continue",
      "info registers rax rdi", "x/2xb $rbx",
      'printf "verified=%d", $ok && $rax == 60 && $rdi == *(unsigned short *)$rbx')
with tempfile.TemporaryDirectory() as directory:
    sample = Path(directory) / "sample"
    sample.write_bytes(b"\x90")
    trace("level1_branches", "disassemble check_gate", "p/x (9 ^ 5) >> 1",
          "break *check_gate", f"run < {sample}", 'printf "verified=%d", $edi == 0x90')
trace("level2_stride", "break *read_record", "run", "disassemble puzzle",
      "info registers rbx rcx", "x/4xg $rbx", "x/32xb $rbx",
      "set $entry = $rbx + $rcx * 8", "stepi 3", "p/x $edx",
      'printf "verified=%d", $rdx == *(unsigned int *)($entry+4)')
trace("level3_frames", "break *frame_ready", "run", "disassemble product",
      "info registers rdi rbp rsp", "set $outer = $rbp", "x/4xg $rbp-16",
      "continue", "info registers rdi rbp rsp", "x/4xg $rbp-16", "p/d $outer - $rbp",
      "set $ok = $outer - $rbp == 32 && *(long *)$rbp == $outer",
      "disable 1", "break *after_child", "continue", "info registers rax rdi",
      "x/1dg $rbp-8", "stepi", "p/d $rax",
      'printf "verified=%d", $ok && $rax == 2')
trace("level4_stack_layout", "break display", "run", "up", "info registers rbp rsp",
      "p &item.name", "p &item.route", "p sizeof item.name",
      "p/d (long)&item.name - (long)$rbp", "disassemble pack",
      'printf "verified=%d", item.route == 201 && (long)&item.name < (long)$rbp')

# The optional repair walkthrough starts on the original broken invoice.
with tempfile.TemporaryDirectory() as directory:
    bill = str(Path(directory) / "bill")
    subprocess.run(["gcc", "-g", "repairs/invoice.s", "repairs/rate.s",
                    "repairs/registers.s", "repairs/invoice_test.c", "-o", bill],
                   check=True)
    trace(bill, "break *invoice", "run", "display/i $pc", "stepi 3",
          "info registers rdi rsi rax", "set $fee = $rsi", "nexti",
          "info registers rdi rsi rax",
          'printf "verified=%d", $fee == 7 && $rsi == 3 && $rax == 12')
