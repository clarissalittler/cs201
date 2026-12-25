"""End-to-end instructor tests. Always use a fresh, extracted student archive."""
from difflib import unified_diff
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

from missions import MISSIONS
from repair import SOURCES
from tests import term_values


def reference(level, source):
    if level == 8:
        return source.replace("        call    rate", "        mov     %rsi, -8(%rbp)\n        call    rate").replace(
            "add     %rsi, %rax", "add     -8(%rbp), %rax")
    if level == 9:
        return source.replace("    unlock_total();\n\n    lock_total();\n", "")
    return source.replace("if (!item->name) {", "if (!item->name) {\n        free(item);").replace(
        "if (item) {", "if (item) {\n        free(item->name);")


class Station(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        subprocess.run(["tar", "-xzf", "cs201-ctf.tar.gz", "-C", directory.name], check=True)
        self.root = Path(directory.name) / "cs201-ctf"
        for name in ("work", ".cedar", "test_station.py", "local_config.h", "INSTRUCTOR.md"):
            self.assertFalse((self.root / name).exists(), name)

    def console(self, *args, stdin="", status=0):
        result = subprocess.run(["./ctf", *map(str, args)], cwd=self.root, input=stdin,
                                text=True, capture_output=True, timeout=20)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout + result.stderr

    def test_board_and_guides(self):
        self.assertIn("0/11 recovered", self.console("progress"))
        for level, mission in enumerate(MISSIONS):
            self.assertIn(mission.title, self.console("guide", level))
            self.assertEqual(len(set(mission.hints)), 3)
        self.assertIn("Choose a level", self.console("open", 11, status=2))
        self.assertIn("Usage", self.console("check", 3, status=2))

    def test_session(self):
        status, _, _, _ = term_values()
        count = len(subprocess.run(["./level0_syscall"], cwd=self.root, capture_output=True).stdout)
        answer = f"{count} {status} {status % 256}"
        log = self.console(stdin="open 00\nhint 0\nnote 0 Two bytes\ncheck 0 0 0 0\n"
                           f"check 0 {answer}\nquit\n")
        self.assertIn("Try again", log)
        self.assertIn("Captured CS201{level0_syscall_", log)
        self.assertIn("1/11 recovered", self.console("progress"))
        for arg, expected in [((), 2), (("1",), 1), ((), 3), ((), 3)]:
            self.assertIn(f"Hint {expected}/3", self.console("hint", 0, *arg))
        self.console("check", 0, 0, 0, 0, status=1)
        self.console("note", 0, "Second line")
        self.console("export", "log.md")
        saved = (self.root / "log.md").read_text()
        self.assertIn("Two bytes\nSecond line", saved)
        self.assertIn("CS201{level0", saved)
        self.assertNotIn("Hint", saved)
        self.console("export", "log.md", status=2)
        self.assertEqual(saved, (self.root / "log.md").read_text())

    def test_repairs(self):
        for level, name in SOURCES.items():
            with self.subTest(level=level):
                self.console("open", level)
                work = self.root / "work" / name
                original = work.read_text()
                self.assertIn("Repair incomplete", self.console("check", level, status=1))
                fixed = reference(level, original)
                work.write_text(fixed)
                self.console("open", level)
                self.assertEqual(work.read_text(), fixed)
                result = self.console("check", level)
                self.assertIn("Captured CS201{repair_", result)
                if os.getenv("SHOW_KEY"):
                    print(f"\nLevel {level} · one possible repair")
                    print("".join(unified_diff(original.splitlines(True), fixed.splitlines(True),
                                               "repairs/" + name, "work/" + name)))
        self.assertIn("3/11 recovered", self.console("progress"))
        work.write_text("this is not C\n")
        self.assertIn("recheck edits", self.console("progress"))
        self.assertIn("Build failed", self.console("check", 10, status=1))
        self.assertIn("2/11 recovered", self.console("progress"))
        self.assertNotIn("CS201{repair_label", self.console("export"))

    def test_partial_repairs(self):
        self.console("open", 8)
        invoice = self.root / "work/invoice.s"
        source = invoice.read_text()
        for reg, message in [("%rbx", "callee-saved"), ("%r9", "expected 19, got 12")]:
            invoice.write_text(source.replace("call    rate", f"mov     %rsi, {reg}\n        call    rate")
                               .replace("add     %rsi", f"add     {reg}"))
            self.assertIn(message, self.console("check", 8, status=1))
        self.console("open", 9)
        counter = self.root / "work/counter.c"
        for _ in range(5):
            self.assertIn("expected 2, got 1", self.console("check", 9, status=1))
        counter.write_text(counter.read_text().replace("    lock_total();", "", 1))
        self.assertIn("holding its mutex", self.console("check", 9, status=1))
        self.console("open", 10)
        label = self.root / "work/label.c"
        source = label.read_text()
        label.write_text(source.replace("free(item);", "free(item->name);\n        free(item);"))
        self.assertIn("second allocation fails | expected 0 live blocks, got 1",
                      self.console("check", 10, status=1))
        self.assertIn("0/11 recovered", self.console("progress"))

    def test_damaged_save(self):
        self.console("hint", 5)
        save = self.root / ".cedar/progress.json"
        save.write_text("{")
        self.assertIn("Unreadable progress", self.console("hint", 5, status=2))
        self.assertEqual(save.read_text(), "{")


if __name__ == "__main__":
    unittest.main(verbosity=2)
