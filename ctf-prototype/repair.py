"""Build student edits with the corresponding local station test driver."""
from pathlib import Path
import os
import signal
import shutil
import subprocess
import tempfile
import zlib

ROOT = Path(__file__).resolve().parent
SOURCES = {8: "invoice.s", 9: "counter.c", 10: "label.c",
           11: "stream.c", 12: "recovery.c", 17: "transmit.c", 18: "dispatch.rs"}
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


def run_driver(binary):
    # The pipe lab forks. Stop the whole local trial if a student's setup hangs.
    with subprocess.Popen([str(binary)], cwd=ROOT, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          start_new_session=True) as process:
        try:
            transcript, _ = process.communicate(timeout=5)
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.communicate()
            raise
        return process.returncode, transcript


def test(level):
    source = prepare(level)
    version = revision(level)
    # Use a fresh executable every time, even after a failed compilation.
    with tempfile.TemporaryDirectory(dir=ROOT / "work") as directory:
        binary = Path(directory) / "test"
        if source.suffix == ".rs":
            if not shutil.which("rustc"):
                raise RuntimeError("Borrowed Time requires rustc with Rust 2021 support. Other levels work without Rust.")
            cmd = ["rustc", "--edition=2021", "-g", "repairs/dispatch_test.rs", "-o", str(binary)]
        else:
            cmd = ["gcc", "-std=c11", "-O0", "-g", "-Wall", "-Wextra", "-Irepairs",
                   "-fstack-protector-strong", "-Wl,-z,noexecstack", str(source),
                   "repairs/" + source.stem + "_test.c", *EXTRA.get(level, []), "-o", str(binary)]
        print(f"Testing {source} ...", flush=True)
        try:
            if source.suffix == ".rs":
                # Show errors in student code before checking the driver's API.
                lint = subprocess.run(["rustc", "--edition=2021", "--crate-type=lib",
                                       "--emit=metadata", str(source), "-o", str(binary) + ".rmeta"],
                                      cwd=ROOT, timeout=15)
                if lint.returncode:
                    print("Build failed. Repair incomplete. Start with the first error in dispatch.rs.")
                    return None
            build = subprocess.run(cmd, cwd=ROOT, timeout=15)
            if build.returncode:
                print("Build failed. Start with the first compiler diagnostic above.")
                return None
            status, transcript = run_driver(binary)
        except subprocess.TimeoutExpired:
            print("Time limit reached. Check loops and whether each lock gets released.")
            return None
        print(transcript.decode(errors="replace"), end="")
        if status or not transcript.endswith(b"All station tests passed.\n"):
            if status < 0:
                print(f"Program stopped by signal {-status}.")
            print(f"Repair incomplete. Edit {source} and run check {level} again.")
            return None
        if revision(level) != version:
            print("The source changed during this run. Check again.")
            return None
        return f"CS201{{repair_{source.stem}_{version}}}"
