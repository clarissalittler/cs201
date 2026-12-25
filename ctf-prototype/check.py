#!/usr/bin/env python3
"""Local practice feedback. Each answer comes from the accompanying build."""
import os
from pathlib import Path
import re
import subprocess
import sys
import zlib

ROOT = Path(__file__).resolve().parent


def run(*cmd, data=b"", bindings=False):
    env = dict(os.environ, LC_ALL="C")
    if bindings:
        env.pop("LD_BIND_NOW", None)
        env.pop("LD_DEBUG_OUTPUT", None)
        env["LD_DEBUG"] = "bindings"
    result = subprocess.run(cmd, cwd=ROOT, input=data, capture_output=True,
                            env=env, timeout=5)
    if result.returncode < 0:
        raise RuntimeError(f"{cmd[0]} stopped by signal {-result.returncode}")
    return result


def output(*cmd):
    result = run(*cmd)
    result.check_returncode()
    return result.stdout.decode(errors="replace")


def number(value):
    try:
        return int(value, 16 if value.lower().lstrip("-").startswith("0x") else 10)
    except ValueError:
        raise ValueError("Use decimal or prefix a hexadecimal number with 0x.") from None


def file_offset(path, section, address):
    for line in output("objdump", "-h", path).splitlines():
        fields = line.split()
        if len(fields) >= 6 and fields[1] == section:
            size, base, _, start = (int(x, 16) for x in fields[2:6])
            if base <= address < base + size:
                return start + address - base
    raise RuntimeError(f"Couldn't locate address in {section} of {path}.")


def syscall(path):
    result = run(path)
    symbols = output("nm", path)
    address = int(re.search(r"^([0-9a-f]+) \w status$", symbols, re.M)[1], 16)
    start = file_offset(path, ".rodata", address)
    word = (ROOT / path).read_bytes()[start:start + 2]
    return [len(result.stdout), int.from_bytes(word, "little"), result.returncode]


def gate(path, args, fields):
    byte, signed = args
    if not 0 <= byte <= 255:
        raise ValueError("The first argument is one unsigned byte (0 through 255).")
    raw = bytes([byte])
    if signed != int.from_bytes(raw, "little", signed=True):
        return fields[1]
    if run(path, data=raw).returncode:
        return fields[0]
    return None


def pair(path, args, fields):
    status = run(path, *map(str, args)).returncode
    if status > 3:
        raise RuntimeError("Unexpected response from the assembly driver.")
    return next((name for i, name in enumerate(fields) if status & (1 << i)), None)


def layout(path):
    lines = output(path).splitlines()
    frame, name, route = [int(line.split()[1], 16) for line in lines[:3]]
    # Measure the boundary using only the program's ordinary argument checks.
    capacity = next(n for n in range(1, 256) if run(path, "a" * n).returncode == 1)
    return [name - frame, route - frame, capacity - 1]


def branch(path):
    listing = output("objdump", "-d", "-j", ".text", "--no-show-raw-insn", path)
    instructions = re.findall(r"^\s*([0-9a-f]+):\s+(.+)$", listing, re.M)
    for (_, cmp), (addr, jump), (following, _) in zip(
            instructions, instructions[1:], instructions[2:]):
        if re.match(r"cmp\w*\s+\$0x3,", cmp) and jump.split()[0] in ("je", "jne"):
            address = int(addr, 16)
            offset = file_offset(path, ".text", address)
            size = int(following, 16) - address
            code = (ROOT / path).read_bytes()[offset:offset + size]
            return [address, offset, code.hex()]
    raise RuntimeError("Couldn't identify the argument-count branch.")


def loader(path):
    result = run(path, bindings=True)
    result.check_returncode()
    calls = []
    libraries = set()
    for line in result.stderr.decode(errors="replace").splitlines():
        if f"binding file {path} " not in line:
            continue
        match = re.search(r" to (.+?) \[\d+\]: .*symbol .(strlen|puts)'", line)
        if match:
            calls.append(match[2])
            libraries.add(Path(match[1]).name)
    if len(calls) != 2 or len(libraries) != 1:
        raise RuntimeError("Expected two lazy bindings from the glibc loader.")
    return calls + list(libraries)


def permissions(path):
    report = output(path).splitlines()
    addresses = [int(row.split()[1], 16) for row in report[:5]]
    regions = []
    for line in report:
        match = re.match(r"([0-9a-f]+)-([0-9a-f]+) ([-rwx]{3})", line)
        if match:
            regions.append((int(match[1], 16), int(match[2], 16), match[3]))
    return [next(mode for lo, hi, mode in regions if lo <= addr < hi)
            for addr in addresses]


# Fields in submission order, then a hint shown on a mismatch.
LEVELS = [
    ("level0_syscall", "count full_status shell_status", syscall,
     "Use %rdx at send_banner. The GDB preview only shows part of the line."),
    ("level1_branches", "byte signed_value", gate,
     "Check both byte comparisons. Undo the last XOR before undoing the shift."),
    ("level2_stride", "offset reading", pair,
     "Start at records, include the field displacement and read four bytes."),
    ("level3_frames", "frame_distance product", pair,
     "Count what call and push save as well as what sub reserves."),
    ("level4_stack_layout", "name_offset route_offset max_length", layout,
     "Subtract pack's frame pointer from the field address. Keep the sign."),
    ("level5_elf_patch", "address file_offset bytes", branch,
     "Use the jump itself, then copy its bytes in file order with no spaces."),
    ("level6_dynamic_link", "first_call second_call library", loader,
     "Read the matching loader lines in order. Omit @plt and ignore repeated call sites."),
    ("level7_nx_permissions", "text rodata data bss stack", permissions,
     "Match each address to its interval. Keep only the first three permissions."),
]


# Address common mistakes without printing the answer.
HINTS = {
    "full_status": "Read the whole value of %rdi at sign_off, before exit.",
    "shell_status": "Run echo $? immediately after the program. Which byte survives?",
    "signed_value": "Interpret the byte you entered. If its high bit is set, subtract 256.",
    "reading": "Read the four bytes at that offset. The least significant comes first.",
    "product": "At each after_child, multiply the returned value by this frame's saved argument.",
    "max_length": "The array must also hold the zero byte that ends the string.",
    "address": "Take the jump's leftmost address. Use a 0x prefix for hex.",
    "file_offset": "Use .text Off + (jump address - .text Address), all in hexadecimal.",
    "library": "Keep only the filename after the last slash, including its version suffix.",
}


def main(argv, capture=None):
    if not argv or argv[0] in ("-h", "--help"):
        print("Run ./check.py LEVEL followed by the observations below. See README.md.")
        for i, (name, fields, _, _) in enumerate(LEVELS):
            print(f"  {i}  {name:23} {fields}")
        return 0
    if argv[0] not in [str(i) for i in range(len(LEVELS))]:
        print("Choose a level from 0 through 7. Run ./check.py for help.")
        return 2
    level = int(argv[0])
    name, fields, observe, hint = LEVELS[level]
    args = argv[1:]
    if len(args) != len(fields.split()):
        print(f"Usage: ./check.py {level} {fields}")
        return 2
    path = "./" + name
    if level <= 4:
        args = list(map(number, args))
    elif level == 5:
        args = [number(args[0]), number(args[1]), args[2].lower()]
    elif level == 7:
        args = [mode.lower() for mode in args]
    names = fields.split()
    if observe in (gate, pair):
        mismatch = observe(path, args, names)
    else:
        expected = observe(path)
        mismatch = next((field for field, given, actual in zip(names, args, expected)
                         if given != actual), None)
    if mismatch:
        print(f"Try again. Recheck {mismatch}. {HINTS.get(mismatch, hint)}")
        return 1
    # A reproducible souvenir for this set of observations, no account or storage.
    token = zlib.crc32(" ".join(map(str, args)).encode())
    flag = f"CS201{{{name}_{token:08x}}}"
    if capture is None:
        print(f"Captured {flag}")
    else:
        capture(flag)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (ValueError, OverflowError) as error:
        print(f"Check the input. {error}", file=sys.stderr)
        sys.exit(2)
    except (OSError, subprocess.SubprocessError, RuntimeError, TypeError,
            IndexError, StopIteration) as error:
        print(f"Couldn't inspect this build ({error}). Check the Linux tools and "
              "binaries listed in README.md.", file=sys.stderr)
        sys.exit(2)
