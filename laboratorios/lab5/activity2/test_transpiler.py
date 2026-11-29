"""Unit and execution tests for the ToyLang-to-JavaScript transpiler."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from transpiler import transpile_file, transpile_line


class TranspilerTests(unittest.TestCase):
    def test_transpiles_supported_instructions(self) -> None:
        self.assertEqual(transpile_line('PRINT "Hello, World!"'), 'console.log("Hello, World!");')
        self.assertEqual(transpile_line("SUM 3, 7"), "console.log(3 + 7);")
        self.assertEqual(transpile_line("SUB 10, 4"), "console.log(10 - 4);")
        self.assertEqual(transpile_line("MUL 6, 7"), "console.log(6 * 7);")
        self.assertEqual(transpile_line("DIV 20, 4"), "console.log(20 / 4);")
        self.assertEqual(transpile_line("LET score = 15"), "let score = 15;")
        self.assertEqual(transpile_line("# Greeting"), "// Greeting")

    def test_handles_unknown_and_malformed_lines_as_comments(self) -> None:
        unknown = transpile_line("JUMP 10", line_number=2)
        self.assertTrue(unknown.startswith("// Unknown instruction (line 2:"))

        bad_sum = transpile_line("SUM 3", line_number=3)
        self.assertTrue(bad_sum.startswith("// Syntax error (line 3:"))

        bad_let = transpile_line("LET 123 = 5", line_number=4)
        self.assertTrue(bad_let.startswith("// Syntax error (line 4:"))

    def test_end_to_end_transpilation_and_node_execution(self) -> None:
        if shutil.which("node") is None:
            self.skipTest("Node.js is not available in PATH.")

        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            src = tmp_path / "sample.txt"
            out = tmp_path / "sample.js"
            src.write_text(
                'PRINT "Start"\nSUM 2, 8\nSUB 9, 4\nMUL 3, 5\nLET x = 12\nDIV x, 3\n',
                encoding="utf-8",
            )
            transpile_file(src, out)

            result = subprocess.run(
                ["node", str(out)],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "Start\n10\n5\n15\n4\n")


if __name__ == "__main__":
    unittest.main()

