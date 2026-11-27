"""Command-line entry point for the Capstone mini-language frontend."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .codegen_x86_64_gas import generate_assembly
from .lexer import LexError
from .parser import ParseError, parse
from .semantic import SemanticError, validate


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Capstone mini-language translator.")
    parser.add_argument("source", type=Path, help=".mini source file")
    parser.add_argument("-o", "--output", type=Path, help=".s assembly output file")
    args = parser.parse_args(argv)

    try:
        source = args.source.read_text(encoding="utf-8")
        program = parse(source)
        validate(program)
        assembly = generate_assembly(program)
    except OSError as error:
        print(f"Error reading {args.source}: {error}", file=sys.stderr)
        return 2
    except (LexError, ParseError, SemanticError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    output_path = args.output or args.source.with_suffix(".s")
    try:
        output_path.write_text(assembly, encoding="utf-8")
    except OSError as error:
        print(f"Error writing {output_path}: {error}", file=sys.stderr)
        return 2

    print(f"Generated assembly: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
