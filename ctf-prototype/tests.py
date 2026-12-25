"""Instructor smoke tests. Run from this directory with make test."""
import math
import os
import re
import subprocess
import unittest

from check import LEVELS, output, run


def term_values():
    # Use the same preprocessor as the assembly, including any term overrides.
    macros = b"STATUS_WORD GATE_BYTE RECORD_INDEX DEPTH\n"
    values = subprocess.check_output(
        ["gcc", "-E", "-P", "-x", "assembler-with-cpp", "-include", "config.h", "-"],
        input=macros)
    return [int(value, 0) for value in values.split()]


class Lab(unittest.TestCase):
    solutions = {}

    @classmethod
    def tearDownClass(cls):
        if os.getenv("SHOW_KEY") and len(cls.solutions) == len(LEVELS):
            for level, solution in sorted(cls.solutions.items()):
                print(f"./check.py {level} {solution}")

    def check_flag(self, level, *fields):
        args = list(map(str, fields))
        result = run("./check.py", str(level), *args)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertIn(f"CS201{{{LEVELS[level][0]}_".encode(), result.stdout)
        self.solutions[level] = " ".join(args) + "  # " + result.stdout.decode().strip()
        for i in range(len(args)):
            wrong = args.copy()
            wrong[i] = "-999" if level < 5 or (level == 5 and i < 2) else "wrong"
            if level == 1 and i == 0:
                wrong = ["0", "0"]  # Consistent representations of a rejected byte.
            result = run("./check.py", str(level), *wrong)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn(b"Try again", result.stdout)
            field = LEVELS[level][1].split()[i]
            self.assertIn(f"Recheck {field}.".encode(), result.stdout)

    def test_syscall(self):
        word, _, _, _ = term_values()
        result = run("./level0_syscall")
        self.assertEqual(result.returncode, word & 255)
        self.assertTrue(result.stdout.endswith(b" reporting in.\n"))
        self.check_flag(0, len(result.stdout), hex(word), word & 255)

    def test_gate(self):
        _, key, _, _ = term_values()
        self.assertEqual(run("./level1_branches").returncode, 1)
        for byte in range(256):
            result = run("./level1_branches", data=bytes([byte]))
            self.assertEqual(result.returncode, int(byte != key))
            self.assertIn(b"passed" if byte == key else b"locked", result.stdout)
        self.check_flag(1, hex(key), key - 256)

    def test_stride(self):
        _, _, index, _ = term_values()
        readings = [0x12345678, 0x8abcde01, 0x9241be03, 0x3715c092]
        self.check_flag(2, index * 8 + 4, hex(readings[index]))

    def test_frames(self):
        _, _, _, depth = term_values()
        self.check_flag(3, 16 + 8 + 8, math.factorial(depth))

    def test_layout(self):
        path = "./level4_stack_layout"
        self.assertIn("__stack_chk_fail", output("readelf", "-Ws", path))
        self.assertIn("Route 201", output(path, "x" * 11))
        self.assertEqual(run(path, "x" * 12).returncode, 1)
        frame, name, route = [int(s, 16) for s in re.findall(
            r"0x[0-9a-f]+", output(path))]
        self.assertEqual(route - name, 12)
        self.check_flag(4, name - frame, route - frame, 11)

    def test_elf(self):
        path = "./level5_elf_patch"
        sections = output("readelf", "-SW", path)
        self.assertNotIn(".symtab", sections)
        self.assertNotIn(".debug_info", sections)
        self.assertIn("expects", output(path))
        self.assertEqual(output(path, "one", "two"), "two\n")
        text = re.search(r"\.text\s+PROGBITS\s+(\w+)\s+(\w+)", sections)
        code = output("objdump", "-d", path)
        jump = re.search(r"cmp\w*\s+\$0x3,.*\n\s*(\w+):\s+([0-9a-f ]+)\s+j(?:ne|e)\s", code)
        addr = int(jump[1], 16)
        offset = addr - int(text[1], 16) + int(text[2], 16)
        self.check_flag(5, hex(addr), hex(offset), jump[2].replace(" ", ""))

    def test_loader(self):
        path = "./level6_dynamic_link"
        for name in ("strlen", "puts"):
            self.assertRegex(output("readelf", "-rW", path),
                             rf"JUMP_SLOT.*\b{name}@")
        self.assertEqual(run(path, "X" * 25).returncode, 1)
        self.check_flag(6, "strlen", "puts", "libc.so.6")

    def test_permissions(self):
        for name, *_ in LEVELS:
            headers = output("readelf", "-lW", name)
            self.assertRegex(headers, r"GNU_STACK.*\sRW\s+0x")
            self.assertNotRegex(headers, r"LOAD.*RWE")
        self.check_flag(7, "r-x", "r--", "rw-", "rw-", "rw-")

    def test_handout_fields(self):
        # The guide and checker should use the same interface in every build.
        with open("README.md", encoding="utf-8") as source:
            guide = source.read()
        for level, (_, fields, *_) in enumerate(LEVELS):
            self.assertIn(f"`./ctf check {level} {fields}`", guide)
        self.assertEqual(guide.count("**Explain** ·"), len(LEVELS))

    def test_usage(self):
        self.assertIn("level7", output("./check.py"))
        for args in [("8",), ("1",), ("1", "256", "0"), ("0", "?", "0", "0")]:
            self.assertEqual(run("./check.py", *args).returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
