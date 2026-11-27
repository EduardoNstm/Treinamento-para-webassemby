import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE_ROOT = ROOT / "src"
HARNESS = Path(__file__).with_name("harness.c")


class EndToEndTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if shutil.which("gcc") is None:
            raise unittest.SkipTest("GCC is not available for integration tests.")
        cls.environment = os.environ.copy()
        existing_path = cls.environment.get("PYTHONPATH")
        cls.environment["PYTHONPATH"] = (
            str(SOURCE_ROOT)
            if not existing_path
            else str(SOURCE_ROOT) + os.pathsep + existing_path
        )

    def _translate_compile_and_run(self, source_path: Path, folder: Path) -> str:
        assembly = folder / "generated.s"
        binary = folder / "program"
        translated = subprocess.run(
            [
                sys.executable,
                "-m",
                "mini_compiler.cli",
                str(source_path),
                "--output",
                str(assembly),
            ],
            cwd=folder,
            env=self.environment,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(
            translated.returncode,
            0,
            f"Translator failed (exit code {translated.returncode}): {translated.stderr}",
        )
        self.assertTrue(assembly.is_file(), "The translator did not create the .s file.")

        compiled = subprocess.run(
            [
                "gcc",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-o",
                str(binary),
                str(HARNESS),
                str(assembly),
            ],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(
            compiled.returncode,
            0,
            f"GCC failed to assemble/link the assembly: {compiled.stderr}",
        )

        executed = subprocess.run(
            [str(binary)], text=True, capture_output=True, check=False
        )
        self.assertEqual(executed.returncode, 0, executed.stderr)
        return executed.stdout

    def test_enunciado_translates_assembles_and_returns_zero(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            result = self._translate_compile_and_run(
                ROOT / "exemplos" / "programa.mini", Path(temporary_directory)
            )
        self.assertEqual(result, "0\n")

    def test_arithmetic_precedence_executes_correctly(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            folder = Path(temporary_directory)
            source = folder / "precedencia.mini"
            source.write_text("var x=3; var y=4; var z=x+y*2;", encoding="utf-8")
            result = self._translate_compile_and_run(source, folder)
        self.assertEqual(result, "11\n")

    def test_invalid_sources_fail_before_assembly_is_written(self):
        cases = [
            ("var x=;", "Expected an integer or identifier"),
            ("var x=1; y=2;", "Undeclared variable"),
        ]
        for source_text, message in cases:
            with self.subTest(source=source_text), tempfile.TemporaryDirectory() as temporary_directory:
                folder = Path(temporary_directory)
                source = folder / "invalid.mini"
                assembly = folder / "invalid.s"
                source.write_text(source_text, encoding="utf-8")
                translated = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "mini_compiler.cli",
                        str(source),
                        "--output",
                        str(assembly),
                    ],
                    cwd=folder,
                    env=self.environment,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertNotEqual(translated.returncode, 0)
                self.assertIn(message, translated.stderr)
                self.assertFalse(assembly.exists())


if __name__ == "__main__":
    unittest.main()
