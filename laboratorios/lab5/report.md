# Technical Report — Lab 5: Mini Expression Interpreter and Mini Syntax Transpiler

## Part I — Activity 1: Mini Expression Interpreter

### 1. Introduction: Interpreters, Compilers, and the eval() Baseline

An **interpreter** is a program that reads source code and executes its operations directly without first producing a standalone native binary for the host CPU. Rather than emitting machine instructions ahead of time, it walks through tokens, syntax trees, or bytecode step by step, computing values on the fly. A **compiler**, by contrast, translates the entire source program into a lower-level target representation—such as assembly or native machine code—before execution begins. Consequently, compilers typically pay an upfront translation cost in exchange for faster runtime performance, whereas interpreters prioritize immediate feedback, portability, and simpler tooling.

Before building a custom interpreter, it is instructive to look at what happens when calling Python's built-in `eval("3 + 5 * 2")`. Although `eval()` returns `13` in a single line, **CPython's own compiler and bytecode virtual machine** are the ones actually parsing and evaluating that string—it simply compiles the text into Python bytecode at runtime and executes it inside the current process. Relying on `eval()` does not constitute building an interpreter because all lexical analysis, grammar rules, precedence resolution, and execution semantics are delegated to the host language rather than defined by our code. More importantly, `eval()` introduces serious security and design risks: passing untrusted input allows arbitrary Python code execution, gives the developer no control over which operators or syntax constructs are permitted, and makes it impossible to tailor error messages to a custom domain language.

---

### 2. Interpreter Design and Implementation

To address those limitations cleanly, [`interpreter.py`](activity1/interpreter.py) separates interpretation into two explicit stages: **tokenization** and **recursive-descent evaluation**.

In the **tokenization** phase, `tokenize(expression)` scans the input string character by character instead of relying on `expression.split()`. Using `.split()` alone breaks as soon as tokens appear without spaces (such as `3+5*2` or `(3 + 5) * 2`) or when negative numbers are written directly next to digits. The character scanner skips arbitrary whitespace, groups multi-digit integers and floating-point literals, recognizes single-character operators (`+`, `-`, `*`, `/`) and parentheses (`(`, `)`), and detects unary minus signs when `-` appears at the start of an expression, right after another operator, or immediately after `(`. Any unrecognized symbol—such as `&`—raises an `InterpreterError` pinpointing its character position.

In the **evaluation** phase, `_ExpressionEvaluator` applies recursive-descent parsing directly over the token list according to standard arithmetic precedence:

```python
def _parse_expression(self) -> Number:
    """Parse addition and subtraction (lowest precedence, left-associative)."""
    left = self._parse_term()
    while self._peek() in {"+", "-"}:
        operator = self._consume()
        right = self._parse_term()
        left = left + right if operator == "+" else left - right
    return left

def _parse_term(self) -> Number:
    """Parse multiplication and division (higher precedence, left-associative)."""
    left = self._parse_factor()
    while self._peek() in {"*", "/"}:
        operator = self._consume()
        right = self._parse_factor()
        if operator == "*":
            left = left * right
        else:
            if right == 0:
                raise InterpreterError("Division by zero is not allowed.")
            left = left / right
    return left
```

Separating the grammar into three levels—`_parse_expression` for `+`/`-`, `_parse_term` for `*`/`/`, and `_parse_factor` for unary signs, parenthesized subexpressions, and numbers—naturally enforces operator precedence (`3 + 5 * 2` evaluates `5 * 2` before adding `3`) while `while` loops guarantee left-to-right associativity (`10 - 3 + 1` evaluates `(10 - 3) + 1 = 8`). Two design decisions make the output both predictable and ergonomic: exact divisions (such as `20 / 4`) are normalized back to `int` via `_normalize_number`, and any structural mistake—such as division by zero, mismatched parentheses, or adjacent binary operators like `3 + * 2`—raises a descriptive `InterpreterError` instead of crashing with a generic Python exception.

---

### 3. Execution Evidence and Validation (Activity 1)

Running `python3 interpreter.py` exercises the four baseline expressions from the assignment (`3 + 5 - 2`, `10 - 3 + 1`, `3 + 5 * 2`, `20 / 4 + 1`) alongside the optional challenge expressions involving parentheses, unary negative numbers, and irregular spacing, plus negative checks for invalid operators and division by zero.

| Expression | Generated Tokens | Result | Rule Verified |
|---|---|---|---|
| `3 + 5 - 2` | `['3', '+', '5', '-', '2']` | `6` | Left-to-right addition and subtraction |
| `10 - 3 + 1` | `['10', '-', '3', '+', '1']` | `8` | Left-associativity of `-` before `+` |
| `3 + 5 * 2` | `['3', '+', '5', '*', '2']` | `13` | Higher precedence of `*` over `+` |
| `20 / 4 + 1` | `['20', '/', '4', '+', '1']` | `6` | Higher precedence of `/` and integer normalization |
| `(3 + 5) * 2` | `['(', '3', '+', '5', ')', '*', '2']` | `16` | Parenthesized grouping override |
| `-4 + 10 / 2` | `['-4', '+', '10', '/', '2']` | `1` | Unary negative number combined with division |
| `12 - ( 3 + 2 ) * 2` | `['12', '-', '(', '3', '+', '2', ')', '*', '2']` | `2` | Extra whitespace, parentheses, and precedence |

![Activity 1 interpreter execution output](activity1/evidences/terminal_interpreter.png)

All behavior is also verified automatically by [`test_interpreter.py`](activity1/test_interpreter.py), where all **7 unit tests** pass.

![Activity 1 unit test suite execution](activity1/evidences/terminal_tests.png)

---

### 4. Reflection on Interpreters (Activity 1)

Building the expression evaluator highlights both the strengths and the inherent boundaries of interpreted execution. The main advantage of an interpreter is **immediacy and flexibility**: programs can be tested, inspected, and modified interactively without a separate build or linking step, and the same Python interpreter logic runs unmodified across operating systems. Because execution happens directly over the parsed structure, implementing dynamic features or rich runtime error reporting is straightforward.

At the same time, several practical limitations appeared during development. First, a naive token-by-token loop cannot handle operator precedence or nested parentheses; moving to recursive descent was the hardest conceptual step, especially making sure unary minus distinguishes between subtraction (`3 - 2`) and negation (`-4` or `3 * -2`). Second, interpreting expressions repeatedly from source text would be noticeably slower than compiled native code for heavy workloads. Finally, turning this arithmetic evaluator into a general-purpose language would require adding symbol tables for variables and assignments, boolean logic and comparison operators, control-flow constructs (`if`/`else`, `while`), user-defined functions with call frames, and lexical scoping.

---

## Part II — Activity 2: Mini Syntax Transpiler

### 5. ToyLang Specification and Translation Rules

A **transpiler** (source-to-source compiler) translates programs written in one high-level language into another high-level language at a comparable level of abstraction, allowing code written in a custom or newer syntax to execute on an existing runtime. For Activity 2, I designed **ToyLang**, a compact imperative line-based language in English whose statements map cleanly to standard JavaScript (`output.js`) executed by Node.js.

| ToyLang Instruction | Example Input | Generated JavaScript | Purpose |
|---|---|---|---|
| `# <comment>` | `# ToyLang sample program` | `// ToyLang sample program` | Single-line comment preservation |
| `PRINT <expr>` | `PRINT "Hello, World!"` | `console.log("Hello, World!");` | Prints string literals, variables, or expressions |
| `SUM <a>, <b>` | `SUM 3, 7` | `console.log(3 + 7);` | Computes and prints addition |
| `SUB <a>, <b>` | `SUB 10, 4` | `console.log(10 - 4);` | Computes and prints subtraction |
| `MUL <a>, <b>` | `MUL 6, 7` | `console.log(6 * 7);` | Computes and prints multiplication |
| `DIV <a>, <b>` | `DIV 20, 4` | `console.log(20 / 4);` | Computes and prints division |
| `LET <name> = <val>` | `LET score = 15` | `let score = 15;` | Declares a JavaScript variable |
| Unknown / malformed | `JUMP 10` | `// Unknown instruction (line 1: JUMP 10)` | Flags invalid lines safely as comments |

---

### 6. Transpiler Implementation

The implementation in [`transpiler.py`](activity2/transpiler.py) reads the input file line by line, identifies the leading keyword, validates operand counts or identifier syntax, and emits the corresponding JavaScript statement:

```python
def transpile_line(line: str, line_number: int | None = None) -> str:
    """Translate a single ToyLang source line into its JavaScript equivalent."""
    stripped = line.strip()
    if not stripped:
        return ""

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
        name, value = name_raw.strip(), value_raw.strip()
        if not _IDENT_RE.match(name) or not value:
            return f"// Syntax error ({prefix}invalid variable declaration): {stripped}"
        return f"let {name} = {value};"

    return f"// Unknown instruction ({prefix}{stripped})"
```

Using a dictionary `_BINARY_INSTRUCTIONS` for `SUM`, `SUB`, `MUL`, and `DIV` keeps the translation uniform and makes it straightforward to add new binary operators without duplicating parsing logic. When an unrecognized instruction or malformed operand list appears, `transpile_line` emits an annotated JavaScript comment containing the line number so the generated file remains valid and easy to debug.

---

### 7. Input/Output Walkthrough and Execution Evidence (Activity 2)

For the sample source file [`program.txt`](activity2/program.txt), the transpiler reads eight instructions (including a variable declaration `LET score = 15` reused in `SUM score, 5` and `PRINT score`) and writes [`output.js`](activity2/output.js), which runs directly on Node.js.

![Activity 2 transpilation and Node.js execution](activity2/evidences/terminal_transpiler.png)

In addition, [`test_transpiler.py`](activity2/test_transpiler.py) verifies individual instruction mappings, syntax-error comment generation, and an end-to-end temporary-file execution through `node`, with all **3 unit tests** passing.

![Activity 2 unit test suite execution](activity2/evidences/terminal_tests.png)

---

### 8. Reflection on Transpilers (Activity 2)

In essence, a **transpiler** bridges two languages at a similar abstraction level by rewriting syntax and idioms from a source language into valid constructs of an established target ecosystem. Instead of building a dedicated virtual machine or generating assembly for every CPU architecture, a transpiler leverages the target runtime—in this case, V8 inside Node.js—for execution, garbage collection, and platform portability.

This line-oriented prototype intentionally keeps parsing simple, which reveals clear limitations: it assumes one statement per line, cannot parse nested control structures such as `if` blocks or loops, does not build an Abstract Syntax Tree (AST), and performs no semantic type checking (for instance, referencing an undeclared variable in `SUM unknown, 1` is only caught when Node.js executes `output.js`). In production software engineering, industrial-strength transpilers solve exactly this portability problem at scale—for example, **TypeScript** compiling static types down to plain JavaScript, **Babel** rewriting modern ECMAScript and JSX syntax for older browsers, **Sass/Less** compiling into standard CSS, and **Kotlin/JS** or **Elm** targeting web runtimes.

---

## 9. Conclusion

Together, the two activities illustrate two complementary approaches to implementing programming languages. Activity 1 demonstrates how an interpreter directly tokenizes, parses with operator precedence, and evaluates expressions at runtime without emitting an intermediate file, while Activity 2 shows how a transpiler maps a custom source syntax onto an existing host language so it can inherit a mature execution engine like Node.js.
