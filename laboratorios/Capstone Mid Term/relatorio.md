# Technical Report — Mini-Language to x86-64 Assembly Translator

## 1. Introduction and architecture decisions

The goal of this project was to design and implement a small compiler that translates a minimal imperative language into executable assembly, following the path from a formal syntax specification to execution on real hardware. Rather than limiting the exercise to a text-only rewrite, I chose to generate **GNU Assembler (GAS)** in AT&T syntax for **Linux x86-64**, following the System V AMD64 calling convention. This made it possible to assemble and link the generated code with the environment's **GCC** (GCC 14.2.0 / Binutils 2.44) and run it natively through a small C helper program ([`harness.c`](tests/integration/harness.c)).

Because the assignment's mini-language has no input or output statements, the translated program is exposed as a `long mini_program(void)` function. Its return value in `%rax` is the final value of the last declared variable. In the reference example, that variable is `c`, making the result of the loop directly observable: when `c` reaches zero, the C program prints `0` in the terminal.

The translator was implemented in **Python 3** (verified with version 3.13.5), using only the standard library to keep the project lightweight and reproducible. Its architecture follows the classic division of a compiler into independent modules: [`lexer.py`](src/mini_compiler/lexer.py) performs lexical analysis; [`parser.py`](src/mini_compiler/parser.py) and [`ast_nodes.py`](src/mini_compiler/ast_nodes.py) build the abstract syntax tree (AST); [`semantic.py`](src/mini_compiler/semantic.py) applies scope and numeric range rules; [`codegen_x86_64_gas.py`](src/mini_compiler/codegen_x86_64_gas.py) emits x86-64 instructions; and [`cli.py`](src/mini_compiler/cli.py) coordinates the full command-line workflow.

---

## 2. Language definition and limitations

Before writing the analyzer, I formalized the syntax in EBNF to remove ambiguity around precedence, associativity, and declaration placement. The complete specification is in [`especificacao-linguagem.md`](especificacao-linguagem.md). A valid program must begin with one or more `var` declarations, followed by a sequence of assignment statements or `while` loops:

```ebnf
program             = declaration, { declaration }, { statement } ;
declaration         = "var", identifier, "=", expression, ";" ;
statement           = assignment | while ;
assignment          = identifier, "=", expression, ";" ;
while               = "while", "(", expression, ">", expression, ")",
                      "{", { statement }, "}" ;

expression          = additive ;
additive            = multiplicative, { ("+" | "-"), multiplicative } ;
multiplicative      = primary, { "*", primary } ;
primary             = integer | identifier ;

identifier          = letter_or_underscore, { letter_or_underscore | digit } ;
integer             = digit, { digit } ;
```

Separating `additive` and `multiplicative` in the grammar gives multiplication higher precedence than addition and subtraction, so `a + b * 2` groups as `a + (b * 2)`. Since the parser consumes repeated operators from left to right, expressions such as `a - b - 1` associate to the left as `(a - b) - 1`.

Semantically, each variable is a signed 64-bit two's-complement integer, and nonnegative decimal literals must be between `0` and `9223372036854775807` ($2^{63} - 1$). Names are case-sensitive, cannot be redeclared, and must exist before they are used, including in a declaration's own initializer.

This mini-language has deliberate limitations that keep the focus on the core translation process. It has no types other than signed 64-bit integers, no division, modulo, unary operators, or parentheses for grouping arithmetic expressions, and restricts control flow to `while` loops using only the `>` comparator. It also has no `if/else`, functions, comments, input/output statements, or local declarations inside `while` blocks. The compiler explicitly rejects constructs outside this set during lexical, syntax, or semantic analysis instead of silently ignoring or partially accepting them.

---

## 3. Translator implementation

Each translator stage receives only output validated by the previous stage. During **lexical analysis**, `tokenize` ([`lexer.py`](src/mini_compiler/lexer.py)) scans the source one character at a time, discarding whitespace and line breaks while recording each token's line and column. Reserved words (`var` and `while`), ASCII identifiers, integer literals, and simple operators become immutable `Token` instances. Any character outside the language stops execution with a `LexError`.

During **syntax analysis**, the `Parser` class ([`parser.py`](src/mini_compiler/parser.py)) implements LL(1) recursive descent and builds an immutable AST defined in [`ast_nodes.py`](src/mini_compiler/ast_nodes.py). Operator precedence and left associativity are enforced directly by the expression methods:

```python
def _additive(self) -> Expression:
    expression = self._multiplicative()
    while self.current.kind in {"PLUS", "MINUS"}:
        operator = self.current.value
        self.position += 1
        expression = BinaryExpression(operator, expression, self._multiplicative())
    return expression

def _multiplicative(self) -> Expression:
    expression = self._primary()
    while self.current.kind == "STAR":
        self.position += 1
        expression = BinaryExpression("*", expression, self._primary())
    return expression
```

Next, `validate` ([`semantic.py`](src/mini_compiler/semantic.py)) walks the AST while maintaining the set of declared variables. Before adding a new identifier to the symbol table, it checks its initializer, rejecting expressions such as `var x = x + 1;`. It also ensures that no literal exceeds `MAX_INTEGER` ($2^{63} - 1$).

After the AST passes validation, `GasCodeGenerator` ([`codegen_x86_64_gas.py`](src/mini_compiler/codegen_x86_64_gas.py)) maps each variable to an 8-byte slot relative to `%rbp` and emits instructions for binary expressions and `while` loops. Sequential unique labels also support nested loops:

```python
def _expression(self, expression: Expression) -> None:
    if isinstance(expression, IntegerLiteral):
        self.lines.append(f"    movabsq ${expression.value}, %rax")
        return
    if isinstance(expression, Variable):
        self.lines.append(f"    movq {self._slot(expression.name)}, %rax")
        return
    self._expression(expression.left)
    self.lines.append("    pushq %rax")
    self._expression(expression.right)
    self.lines.extend(["    movq %rax, %rcx", "    popq %rax"])
    instruction = {"+": "addq", "-": "subq", "*": "imulq"}.get(expression.operator)
    self.lines.append(f"    {instruction} %rcx, %rax")
```

Finally, [`harness.c`](tests/integration/harness.c) bridges the generated assembly and the operating system. It declares the external `mini_program` function and prints its integer return value:

```c
#include <stdio.h>

extern long mini_program(void);

int main(void) {
    printf("%ld\n", mini_program());
    return 0;
}
```

---

## 4. Annotated translation of the assignment program

Consider the program proposed in the assignment ([`exemplos/programa.mini`](exemplos/programa.mini)):

```c
var a = 3;
var b = 5;
var c = a + b;
while (c > 0) {
    c = c - 1;
}
```

The translation produces `build/programa.s`. The relevant assembly is shown below with comments explaining each stage:

```asm
.text
.globl mini_program
.type mini_program, @function
mini_program:
    pushq %rbp
    movq %rsp, %rbp
    subq $32, %rsp            # Reserve 32 bytes (3 vars = 24 bytes, aligned to 16)

    # 1. Initialize variables in memory (stack slots)
    movabsq $3, %rax
    movq %rax, -8(%rbp)       # a = 3
    movabsq $5, %rax
    movq %rax, -16(%rbp)      # b = 5

    # 2. Arithmetic operation: c = a + b
    movq -8(%rbp), %rax       # Load a into %rax
    pushq %rax                # Save the left operand on the stack
    movq -16(%rbp), %rax      # Load b into %rax
    movq %rax, %rcx           # Move the right operand to %rcx
    popq %rax                 # Restore the left operand to %rax
    addq %rcx, %rax           # %rax <- a + b
    movq %rax, -24(%rbp)      # Store the result in c

    # 3. Control flow: while (c > 0)
.Lwhile_start_0:
    movq -24(%rbp), %rax      # Load c (left side of the condition)
    pushq %rax
    movabsq $0, %rax           # Load 0 (right side of the condition)
    movq %rax, %rcx
    popq %rax
    cmpq %rcx, %rax           # Compare c with 0 (%rax - %rcx sets flags)
    jle .Lwhile_end_0         # If c <= 0, exit the loop

    # Loop body: c = c - 1
    movq -24(%rbp), %rax
    pushq %rax
    movabsq $1, %rax
    movq %rax, %rcx
    popq %rax
    subq %rcx, %rax           # %rax <- c - 1
    movq %rax, -24(%rbp)      # Update c in memory
    jmp .Lwhile_start_0       # Return to the condition check

.Lwhile_end_0:
    movq -24(%rbp), %rax      # Set the final value of c as the function return value
    leave
    ret
.size mini_program, .-mini_program
.section .note.GNU-stack,"",@progbits
```

This code makes the three requested elements explicit. First, variables live in stack memory at addresses relative to the base pointer (`-8(%rbp)` for `a`, `-16(%rbp)` for `b`, and `-24(%rbp)` for `c`). Second, arithmetic uses an evaluation-stack strategy: the left operand is computed in `%rax` and preserved with `pushq %rax`; after computing the right operand and moving it to `%rcx`, the left value is restored with `popq %rax`, and the arithmetic instruction (`addq`, `subq`, or `imulq`) combines both values in `%rax`. Third, the `while` loop tests its condition at the top using `cmpq %rcx, %rax` (AT&T syntax evaluates `%rax - %rcx`) and jumps to `.Lwhile_end_0` with `jle` when `c > 0` is no longer true. At the end of the body, `jmp` returns control to `.Lwhile_start_0`. The final `.section .note.GNU-stack` directive marks the stack as non-executable when linking, avoiding security warnings from GCC.

![Full contents of the generated build/programa.s file](evidencias/04-assembly-gerado.png)

---

## 5. Practical validation and execution evidence

The compiler was validated with automated `unittest` tests, direct execution of the binary linked with GCC, and command-line rejection tests.

In the main check, I translated the assignment program into `build/programa.s`, compiled it with `tests/integration/harness.c` using `-Wall -Wextra -Werror`, and ran the resulting binary. It printed exactly `0` to standard output.

![Translation, compilation, and execution of the example program](evidencias/01-traducao-execucao.png)

The unit suite contains **22 tests** covering the lexer, parser, semantic analysis, and code generation. The integration suite runs **3 end-to-end tests** with GCC.

![Run of the 22 unit tests](evidencias/02-testes-unitarios.png)

![Run of the 3 integration tests](evidencias/03-testes-integracao.png)

Finally, the CLI's error handling was exercised in the terminal. Lexical, syntax, and semantic errors exit with status `1` and a clear line/column diagnostic. An expression combining precedence (`2 + 3 * 4`) compiles and runs correctly, returning `14`.

![CLI validation of lexical, syntax, and semantic errors, plus operator precedence](evidencias/05-validacao-erros-e-precedencia.png)

---

## 6. How a production compiler would process the same program

Although this translator reproduces the front-end stages of a compiler, a production compiler such as GCC or LLVM/Clang goes much further in its intermediate stages and final code generation. Processing begins similarly with **lexical analysis** and **syntax analysis**, followed by richer **semantic analysis** that builds complete symbol tables, resolves nested scopes, and checks type compatibility and implicit conversions.

The main difference appears after the front end, when the AST is translated into a machine-independent **Intermediate Representation (IR)** such as GCC's GIMPLE/RTL or LLVM IR, often structured in **SSA** form (*Static Single Assignment*). The compiler applies multiple **optimization** passes to this IR. For the assignment program, an optimizing compiler could use constant propagation and *constant folding* to determine at compile time that `a = 3`, `b = 5`, and `c = 8`. At levels such as `-O2` or `-O3`, Scalar Evolution analysis could recognize that the loop only decrements `c` from `8` to `0` without external side effects. The loop could then be eliminated entirely, leaving a function that clears `%rax` and returns (`xorl %eax, %eax; ret`) without allocating a stack frame.

During final **code generation**, a production compiler would also apply microarchitecture-aware instruction selection and register allocation using graph coloring or *linear scan*, keeping variables in CPU registers instead of repeatedly storing them to and loading them from the stack.

| Stage / aspect | Capstone mini-translator | Production compiler (GCC / Clang) |
|---|---|---|
| **Lexical and syntax analysis** | ASCII tokens and recursive LL(1) parser | Full tokenization, preprocessor, and error recovery |
| **Semantic analysis** | Single declaration, global scope, and 64-bit range | Full type system, nested scopes, and promotions |
| **Intermediate representation** | None (generates assembly directly from the AST) | Machine-independent SSA IR (LLVM IR / GIMPLE) |
| **Optimizations** | None | *Constant folding*, dead-code and loop elimination |
| **Variable allocation** | Fixed stack slots (`-8(%rbp)`, `-16(%rbp)`, ...) | Physical registers allocated by graph coloring |

---

## 7. AOT and JIT compilation

The workflow implemented here—translating source code to assembly, assembling it with GAS/GCC, and producing a native executable before running it—is an **AOT** (*Ahead-Of-Time*) approach. The analysis, code generation, and optimization costs are paid up front during the build. When the user runs the binary, the operating system loads ready-to-run machine instructions into memory, providing immediate startup, lower runtime memory use, and predictable performance.

By contrast, a **JIT** (*Just-In-Time*) environment, common in virtual machines such as the JVM, V8, or PyPy, delays native code generation until the program is running. Initially, code is often interpreted or executed as bytecode while the runtime gathers profiling data and identifies hot paths, such as a `while` loop executed millions of times. Once a section passes a threshold, the JIT compiler translates it into optimized machine code and may specialize it based on behavior observed during execution.

| Criterion | AOT compilation | JIT compilation |
|---|---|---|
| **When translation happens** | Before execution (build time) | During execution (runtime) |
| **Startup time** | Immediate (native binary is ready) | Longer (VM warm-up and initial compilation) |
| **Optimizations** | Static, based only on source code | Dynamic, guided by runtime profiling |
| **Memory use** | Lower (no resident compiler) | Higher (VM, profiling, and code cache) |
| **Fit for this example** | Ideal for a short program with 8 iterations | Useful for servers and long-running or polymorphic loops |

---

## 8. Reflection on the functional paradigm

If the same problem were solved in a pure functional language such as **Haskell**, the model centered on mutable state would disappear. In the mini-language's imperative style, computation repeatedly modifies the contents of the same memory location (`-24(%rbp)` for `c`) inside a `while` loop. In a pure functional language, variables are immutable: once an identifier is bound to a value, it cannot be overwritten.

Consequently, instead of loops based on destructive reassignment, control flow is expressed through **recursion** over values passed as function arguments. The same logic can be written in Haskell as follows:

```haskell
countDownToZero :: Integer -> Integer
countDownToZero n
  | n <= 0    = n
  | otherwise = countDownToZero (n - 1)

result :: Integer
result =
  let a = 3
      b = 5
      c = a + b
   in countDownToZero c
```

The structural difference is significant. In the functional version, each call to `countDownToZero (n - 1)` describes a new application of the function to the new value `n - 1`, without writing to a fixed memory slot. Since the recursive call is in the final position (*tail recursion*), functional compilers such as GHC can transform it into a direct machine-code jump through tail-call optimization (TCO), reusing the same activation record and avoiding stack growth. This brings the final executable closer to the imperative loop, even though it starts from a declarative abstraction without mutation. Another notable difference is numeric semantics: the mini-language uses fixed-width 64-bit integers with wraparound, while Haskell's `Integer` type has arbitrary precision and requires runtime support when values exceed the processor word size.

---

## 9. Conclusion

Building the translator connected formal language theory to execution on real x86-64 hardware. The clear separation between lexer, recursive-descent parser, semantic checker, and GAS generator made it possible to validate each rule independently and confirm command-line diagnostics. The 22 unit tests and 3 GCC integration tests ensure that valid programs and invalid inputs behave as specified.
