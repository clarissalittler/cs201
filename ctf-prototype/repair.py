"""Build student edits with the corresponding local station test driver."""
from pathlib import Path
import subprocess
import tempfile
import zlib

ROOT = Path(__file__).resolve().parent
SOURCES = {8: "invoice.s", 9: "counter.c", 10: "label.c"}
EXTRA = {8: ["repairs/rate.s", "repairs/registers.s"], 9: ["-pthread"],
         10: ["-Wl,--wrap=malloc,--wrap=free", "-fno-builtin-malloc", "-fno-builtin-free"]}


def prepare(level):
    source = Path("work") / SOURCES[level]
    path = ROOT / source
    path.parent.mkdir(exist_ok=True)
    starter = ROOT / "repairs" / source.name
    try:
        with path.open("xb") as dest:
            dest.write(starter.read_bytes())
    except FileExistsError:
        pass
    return source


def revision(level):
    source = ROOT / "work" / SOURCES[level]
    return f"{zlib.crc32(source.read_bytes()):08x}" if source.is_file() else None


def test(level):
    source = prepare(level)
    version = revision(level)
    # Use a fresh executable every time, even after a failed compilation.
    with tempfile.TemporaryDirectory(dir=ROOT / "work") as directory:
        binary = Path(directory) / "test"
        cmd = ["gcc", "-std=c11", "-O0", "-g", "-Wall", "-Wextra", "-Irepairs",
               "-fstack-protector-strong", "-Wl,-z,noexecstack", str(source),
               "repairs/" + source.stem + "_test.c", *EXTRA[level], "-o", str(binary)]
        print(f"Testing {source} ...", flush=True)
        try:
            build = subprocess.run(cmd, cwd=ROOT, timeout=15)
            if build.returncode:
                print("Build failed. Start with the first compiler diagnostic above.")
                return None
            result = subprocess.run([str(binary)], cwd=ROOT, stdin=subprocess.DEVNULL,
                                    capture_output=True, timeout=5)
        except subprocess.TimeoutExpired:
            print("Time limit reached. Check loops and whether each lock gets released.")
            return None
        print((result.stdout + result.stderr).decode(errors="replace"), end="")
        if result.returncode or not result.stdout.endswith(b"All station tests passed.\n"):
            if result.returncode < 0:
                print(f"Program stopped by signal {-result.returncode}.")
            print(f"Repair incomplete. Edit {source} and run check {level} again.")
            return None
        if revision(level) != version:
            print("The source changed during this run. Check again.")
            return None
        return f"CS201{{repair_{source.stem}_{version}}}"
