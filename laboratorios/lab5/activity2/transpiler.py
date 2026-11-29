"""Mini syntax transpiler that converts ToyLang programs into executable JavaScript."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

_BINARY_INSTRUCTIONS = {
    "SUM": "+",
    "SUB": "-",
    "MUL": "*",
    "DIV": "/",
}

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _split_two_operands(argument_text: str) -> tuple[str, str] | None:
    """Split a comma-separated binary instruction payload into two operands."""
    parts = [part.strip() for part in argument_text.split(",")]
    if len(parts) != 2 or not parts[0] or not parts[1]:
        return None
    return parts[0], parts[1]


def transpile_line(line: str, line_number: int | None = None) -> str:
    """Translate a single ToyLang source line into its JavaScript equivalent."""
    stripped = line.strip()
    if not stripped:
        return ""

    # Preserve ToyLang '#' comments as JavaScript '//' comments
    if stripped.startswith("#"):
        comment_body = stripped[1:].strip()
        return f"// {comment_body}" if comment_body else "//"

    parts = stripped.split(None, 1)
    keyword = parts[0].upper()
    argument = parts[1].strip() if len(parts) > 1 else ""
    prefix = f"line {line_number}: " if line_number is not None else ""

    if keyword == "PRINT" and argument:
        return f"console.log({argument});"

    if keyword in _BINARY_INSTRUCTIONS:
        operands = _split_two_operands(argument)
        if operands is None:
            return f"// Syntax error ({prefix}expected two comma-separated operands): {stripped}"
        left, right = operands
        operator = _BINARY_INSTRUCTIONS[keyword]
        return f"console.log({left} {operator} {right});"

    if keyword == "LET":
        if "=" not in argument:
            return f"// Syntax error ({prefix}expected '=' in LET statement): {stripped}"
        name_raw, value_raw = argument.split("=", 1)
        name = name_raw.strip()
        value = value_raw.strip()
        if not _IDENT_RE.match(name) or not value:
            return f"// Syntax error ({prefix}invalid variable declaration): {stripped}"
        return f"let {name} = {value};"

    return f"// Unknown instruction ({prefix}{stripped})"


def transpile_file(input_path: Path | str, output_path: Path | str) -> list[str]:
    """Read a ToyLang source file, transpile every line, and write JavaScript output."""
    source_path = Path(input_path)
    target_path = Path(output_path)

    source_lines = source_path.read_text(encoding="utf-8").splitlines()
    js_lines = [
        transpile_line(raw_line, line_number=index)
        for index, raw_line in enumerate(source_lines, start=1)
    ]

    target_path.write_text("\n".join(js_lines) + "\n", encoding="utf-8")
    return js_lines


def main(argv: list[str] | None = None) -> int:
    default_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        description="Transpile a ToyLang program file into executable JavaScript."
    )
    parser.add_argument(
        "input_file",
        nargs="?",
        default=str(default_dir / "program.txt"),
        help="Path to the ToyLang input file (default: program.txt)",
    )
    parser.add_argument(
        "output_file",
        nargs="?",
        default=str(default_dir / "output.js"),
        help="Path to the generated JavaScript file (default: output.js)",
    )
    args = parser.parse_args(argv)

    js_lines = transpile_file(args.input_file, args.output_file)
    print(
        f"Transpilation completed: {Path(args.input_file).name} -> "
        f"{Path(args.output_file).name} ({len(js_lines)} lines)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
