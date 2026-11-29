# Lab 5 — Mini Expression Interpreter and Mini Syntax Transpiler

This directory contains both practical activities for Week 5 of the Programming Languages course, implemented completely in English:

1. **Activity 1 — Mini Arithmetic Expression Interpreter (`activity1/`):** a character-level tokenizer and recursive-descent evaluator in Python supporting `+`, `-`, `*`, `/`, parentheses, unary negative numbers, arbitrary whitespace, and structured error handling.
2. **Activity 2 — Mini Syntax Transpiler (`activity2/`):** a line-oriented source-to-source transpiler in Python that converts a custom English toy language (**ToyLang**) into executable JavaScript (`output.js`), verified directly with Node.js.

The full technical report covering architecture, design decisions, step-by-step execution walkthroughs, terminal evidence, and comparative reflections is available in [`report.md`](report.md).

## Requirements

- **Python:** 3.10 or higher (verified on Python 3.13.5), standard library only.
- **Node.js:** Required to execute the transpiled JavaScript output in Activity 2 (verified on Node.js v24.18.0).

## Project Structure

```text
lab5/
├── .gitignore
├── README.md
├── report.md
├── activity1/
│   ├── interpreter.py
│   ├── test_interpreter.py
│   └── evidences/
│       ├── execution_output.txt
│       ├── terminal_interpreter.png
│       └── terminal_tests.png
└── activity2/
    ├── transpiler.py
    ├── test_transpiler.py
    ├── program.txt
    ├── output.js
    └── evidences/
        ├── execution_output.txt
        ├── terminal_transpiler.png
        └── terminal_tests.png
```

## How to Run

### Activity 1 — Mini Expression Interpreter

Run the built-in validation suite (covering the four required expressions, optional challenge cases with parentheses and negative numbers, and error-handling checks) from `laboratorios/lab5/activity1`:

```bash
python3 interpreter.py
```

You can also evaluate a custom expression directly from the command line or run the unit tests:

```bash
python3 interpreter.py "(3 + 5) * 2 - 4"
python3 -m unittest test_interpreter.py -v
```

### Activity 2 — Mini Syntax Transpiler

Transpile `program.txt` into `output.js`, run the generated JavaScript file with Node.js, and execute the automated tests from `laboratorios/lab5/activity2`:

```bash
python3 transpiler.py
node output.js
python3 -m unittest test_transpiler.py -v
```

## Summary of Results

- **Activity 1:** Evaluated `3 + 5 - 2 = 6`, `10 - 3 + 1 = 8`, `3 + 5 * 2 = 13`, `20 / 4 + 1 = 6`, `(3 + 5) * 2 = 16`, `-4 + 10 / 2 = 1`, and `12 - ( 3 + 2 ) * 2 = 2`, while rejecting malformed expressions and division by zero; all **7 unit tests** pass.
- **Activity 2:** Transpiled `program.txt` (exercising `PRINT`, `SUM`, `SUB`, `MUL`, `DIV`, `LET`, and `#` comments) into valid `output.js`, producing `Hello, World!`, `10`, `6`, `42`, `5`, `20`, and `15` under `node output.js`; all **3 unit tests** pass.

