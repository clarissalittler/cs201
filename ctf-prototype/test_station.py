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


OBSERVATIONS = {13: (24, 21, 12, 18), 14: ("C", "L", "Q", 212),
                15: (1, 2, 1, 4), 16: (8, 16, 8, 8)}


def reference(level, source):
    if level == 8:
        return source.replace("        call    rate", "        mov     %rsi, -8(%rbp)\n        call    rate").replace(
            "add     %rsi, %rax", "add     -8(%rbp), %rax")
    if level == 9:
        return source.replace("    unlock_total();\n\n    lock_total();\n", "")
    if level == 10:
        return source.replace("if (!item->name) {", "if (!item->name) {\n        free(item);").replace(
            "if (item) {", "if (item) {\n        free(item->name);")
    if level == 11:
        return source[:source.index("        if (chunk")] + r"""        if (chunk[i] == '\n') {
            if (!client->discard) {
                client->pending[client->used] = '\0';
                emit(client, client->pending);
            }
            client->used = 0;
            client->discard = false;
        } else if (!client->discard) {
            if (client->used == LIMIT)
                client->discard = true;
            else
                client->pending[client->used++] = chunk[i];
        }
    }
}

void disconnect(struct stream *client) {
    client->used = 0;
    client->discard = false;
}
"""
    if level == 12:
        return source.replace("(void)mirror;", "close(mirror);")
    if level == 17:
        return source[:source.index("    ssize_t sent")] + """    size_t offset = 0;
    while (offset < length) {
        ssize_t sent = station_send(data + offset, length - offset);
        if (sent < 0 && errno == EINTR)
            continue;
        if (sent <= 0)
            return -1;
        offset += (size_t)sent;
    }
    return 0;
}
"""
    if level == 18:
        return (source.replace("let bytes = name.len()", "let bytes = saved.len()")
                .replace("let old = name.as_str()", "let old = name.len()")
                .replace("old.len()", "old").replace("-> &str", "-> String")
                .replace("    &label", "    label"))
    raise ValueError(level)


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
        self.assertIn("0/19 recovered", self.console("progress"))
        for level, mission in enumerate(MISSIONS):
            self.assertIn(mission.title, self.console("guide", level))
            self.assertEqual(len(set(mission.hints)), 3)
        self.assertIn("Choose a level", self.console("open", 19, status=2))
        self.assertIn("Usage", self.console("check", 3, status=2))

    def test_session(self):
        status, _, _, _ = term_values()
        count = len(subprocess.run(["./level0_syscall"], cwd=self.root, capture_output=True).stdout)
        answer = f"{count} {status} {status % 256}"
        log = self.console(stdin="open 00\nhint 0\nnote 0 Two bytes\ncheck 0 0 0 0\n"
                           f"check 0 {answer}\nquit\n")
        self.assertIn("Try again", log)
        self.assertIn("Captured CS201{level0_syscall_", log)
        self.assertIn("1/19 recovered", self.console("progress"))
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
        self.assertIn("7/19 recovered", self.console("progress"))
        work = self.root / "work/label.c"
        work.write_text("this is not C\n")
        self.assertIn("recheck edits", self.console("progress"))
        self.assertIn("Build failed", self.console("check", 10, status=1))
        self.assertIn("6/19 recovered", self.console("progress"))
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
        self.assertIn("0/19 recovered", self.console("progress"))

    def test_records(self):
        for level, values in OBSERVATIONS.items():
            with self.subTest(level=level):
                self.assertIn("03:", self.console("evidence", level))
                usage = self.console("check", level, status=2)
                self.assertIn("Usage", usage)
                fields = usage.split()[-len(values):]
                feedback = set()
                for index in range(len(values)):
                    wrong = list(values)
                    wrong[index] = "99"
                    message = self.console("check", level, *wrong, status=1)
                    self.assertIn(f"Recheck {fields[index]}. ", message)
                    feedback.add(message.split(". ", 1)[1])
                self.assertEqual(len(feedback), len(values))
                success = self.console("check", level, *values)
                self.assertIn("CS201{outage_", success)
                if os.getenv("SHOW_KEY"):
                    print("./ctf check", level, *values, " #", success.splitlines()[0])
        self.assertIn("4/8 records", self.console("outage"))
        if os.getenv("SHOW_KEY"):
            print("./ctf verdict 13 14 12 15")

    def test_incident(self):
        self.assertIn("0/8 records", self.console("outage"))
        self.assertIn("Recover", self.console("verdict", 13, 14, 12, 15, status=1))
        self.assertIn("11 through 18", self.console("evidence", 0, status=2))
        self.console("note", 9, "An earlier investigation")
        for level in [14, 15, 13, 12, 16, 17, 11, 18]:
            self.assertIn("evidence", self.console("open", level))
            self.assertIn("03:", self.console("evidence", level))
            if level in SOURCES:
                path = self.root / "work" / SOURCES[level]
                path.write_text(reference(level, path.read_text()))
            self.console("check", level, *OBSERVATIONS.get(level, ()))
            if level == 12:
                self.assertIn("Revisit", self.console("verdict", 14, 13, 12, 15, status=1))
                msg = self.console("verdict", 13, 14, 12, 15)
                self.assertIn("Incident reconstruction", msg)
                self.assertNotIn("NORTH DEPOT ONLINE", msg)
        self.assertIn("NORTH DEPOT ONLINE", self.console("outage"))
        report = self.console("export")
        self.assertIn("An earlier investigation", report)
        self.assertIn("8/8 records", report)
        self.assertEqual(report.count("CS201{"), 8)
        (self.root / "work/recovery.c").write_text("changed")
        self.assertNotIn("Incident reconstruction", self.console("outage"))
        self.assertNotIn("NORTH DEPOT ONLINE", self.console("export"))

    def test_stream_checkpoints(self):
        self.console("open", 11)
        path = self.root / "work/stream.c"
        first = self.console("check", 11, status=1)
        self.assertIn("unfinished IN | expected silence", first)
        self.assertNotIn("2. Clients", first)
        fixed = reference(11, path.read_text())
        path.write_text(fixed.split("void disconnect")[0] +
                        "void disconnect(struct stream *client) { (void)client; }\n")
        second = self.console("check", 11, status=1)
        self.assertIn("slot reuse", second)
        self.assertNotIn("3. Limits", second)
        path.write_text(fixed.replace("client->discard = true;", "client->discard = false;"))
        third = self.console("check", 11, status=1)
        self.assertIn("overlong, then valid", third)
        self.assertNotIn("slot reuse", third)
        self.assertIn("0/8 records", self.console("outage"))

    def test_send_rehearsal(self):
        self.assertIn("interrupted twice", self.console("evidence", 17))
        report = self.console("check", 17, status=1)
        self.assertIn("63 bytes remain", report)
        self.assertIn("Interrupted", report)
        self.assertLess(report.index("03:17 report"), report.index("empty block"))
        path = self.root / "work/transmit.c"
        fixed = reference(17, path.read_text())
        path.write_text(fixed.replace("length - offset", "length"))
        self.assertIn("expected a request for 63, got 100", self.console("check", 17, status=1))
        path.write_text(fixed.replace("if (sent < 0 && errno == EINTR)", "if (sent < 0)"))
        self.assertIn("previous call failed", self.console("check", 17, status=1))

    def test_incident_near_misses(self):
        for level in (11, 12, 17, 18):
            self.console("open", level)
            path = self.root / "work" / SOURCES[level]
            starter = path.read_text()
            fixed = reference(level, starter)
            if level == 11:
                bad = fixed.replace("client->discard = false;", "/* no reset */")
                diagnostic = "overlong"
            elif level == 12:
                bad = fixed.replace("close(mirror);", "close(5);")
                diagnostic = "would block"
            elif level == 17:
                bad = fixed.replace("data + offset", "data")
                diagnostic = "next unsent offset"
            else:
                bad = fixed.replace("saved.len()", "saved.chars().count()")
                diagnostic = "archive must count bytes"
            path.write_text(bad)
            self.assertIn(diagnostic, self.console("check", level, status=1))
        self.assertIn("0/8 records", self.console("outage"))

    def test_measurements(self):
        output = subprocess.check_output(["./outage/route"], cwd=self.root, text=True)
        self.assertEqual(output.count("sum 131064401"), 8)
        self.assertEqual(output.count("columns"), 4)
        self.assertEqual(output.count("rows"), 4)
        captured = subprocess.check_output(["./outage/ghost"], cwd=self.root, text=True)
        self.assertEqual(captured.count("ALARM 41"), 2)

    def test_damaged_save(self):
        self.console("hint", 5)
        save = self.root / ".cedar/progress.json"
        save.write_text("{")
        self.assertIn("Unreadable progress", self.console("hint", 5, status=2))
        self.assertEqual(save.read_text(), "{")


if __name__ == "__main__":
    unittest.main(verbosity=2)
