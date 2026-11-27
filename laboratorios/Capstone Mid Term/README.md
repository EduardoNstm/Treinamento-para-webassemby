# Capstone Mid Term — Mini-Language to x86-64 Assembly Translator

This project implements a small educational compiler that translates programs written in a minimal imperative language into **GNU Assembler (GAS)** for **Linux x86-64** (AT&T syntax, System V AMD64 calling convention). It walks through the essential stages of compilation, from reading source characters to generating executable machine code, while keeping the implementation simple, modular, and easy to inspect.

The formal grammar and semantic rules are documented in [`especificacao-linguagem.md`](especificacao-linguagem.md). The full discussion of design decisions, a line-by-line analysis of the generated assembly, and the comparisons requested by the assignment are in [`relatorio.md`](relatorio.md).

## Architecture and requirements

The translator is written entirely in **Python 3** (version 3.10 or later), using only the standard library. **GCC** and a small C helper program (`harness.c`) are used to assemble and link the generated assembly into an executable and validate it in the integration tests. The harness calls the generated function and prints its return value.

The complete workflow was verified on Linux x86-64 with **Python 3.13.5**, **GCC 14.2.0**, and **GNU Assembler / Binutils 2.44**.

## Project structure

```text
.
├── especificacao-linguagem.md     # EBNF grammar, precedence, and semantic rules
├── README.md                      # Usage guide and project overview
├── relatorio.md                   # Full technical report in Markdown
├── exemplos/
│   └── programa.mini              # Assignment example program
├── src/mini_compiler/
│   ├── __init__.py
│   ├── ast_nodes.py               # Immutable abstract syntax tree (AST) nodes
│   ├── lexer.py                   # Lexer with line and column tracking
│   ├── parser.py                  # Recursive-descent parser
│   ├── semantic.py                # Scope, declaration, and range checks
│   ├── codegen_x86_64_gas.py      # x86-64 GAS code generator
│   └── cli.py                     # Command-line interface
├── tests/
│   ├── unit/                      # Isolated tests for each stage (22 cases)
│   └── integration/               # C harness and end-to-end GCC tests (3 cases)
└── evidencias/                    # Terminal captures of execution and tests
```

## Translating and running the example

From this directory (`Capstone Mid Term`), the following commands translate the assignment program to assembly, assemble and link it with the C harness, and run the resulting executable:

```bash
mkdir -p build
PYTHONPATH=src python3 -m mini_compiler.cli exemplos/programa.mini --output build/programa.s
gcc -Wall -Wextra -Werror -o build/programa tests/integration/harness.c build/programa.s
./build/programa
```

The expected output is `0`: `c` starts at `a + b` (`3 + 5 = 8`) and is decremented to zero by the `while (c > 0)` loop. If `--output` is omitted, the CLI writes the `.s` file next to the input file. If the source contains lexical, syntax, or semantic errors, the translator prints a diagnostic to `stderr`, exits with a nonzero status, and does not create the output file.

## Running the tests

The project includes `unittest` suites that validate each module in isolation as well as the complete pipeline with GCC:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests/unit -v
PYTHONPATH=src python3 -m unittest discover -s tests/integration -v
```

The **22 unit tests** cover tokenization, position tracking, operator precedence and associativity, nested loops, declaration rules, and expected assembly snippets. The **3 integration tests** compile and run real programs with GCC and confirm that invalid input is rejected before code generation. Five captures of these runs, including generated assembly and CLI error tests, are collected in [`evidencias/`](evidencias/).

## Mini-language scope and limitations

This minimal language is intentionally limited to keep the focus on the compilation process:

- All variables must be declared with `var` at the beginning of the program and store signed 64-bit integers.
- Expressions support nonnegative decimal literals, identifiers, and the binary operators `+`, `-`, and `*`, with the usual multiplication precedence.
- Control flow is limited to `while (expr > expr) { ... }`; declarations inside the block are not supported.
- Since the language has no input or output statements, generated code returns the final value of the last declared variable so the C harness can display it.

Parentheses in arithmetic expressions, division, unary operators, other comparison operators, `if` conditionals, functions, and comments are outside the grammar and are explicitly rejected by the compiler.
