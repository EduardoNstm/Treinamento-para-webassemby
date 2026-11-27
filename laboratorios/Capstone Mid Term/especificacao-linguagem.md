# Mini-Language Specification

This specification formally defines the syntax and semantic behavior accepted by the translator. It covers the features requested in the assignment—integer variables, basic arithmetic (`+`, `-`, `*`), and `while` loops—with rules precise enough to make compiler behavior and test cases predictable and unambiguous.

## EBNF grammar

The structure of a valid program is described by the following grammar:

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
letter_or_underscore = "A" … "Z" | "a" … "z" | "_" ;
digit               = "0" … "9" ;
```

Whitespace, tabs, and line breaks are only token separators and are ignored outside numbers and identifiers. The words `var` and `while` are reserved and cannot be used as variable names. Identifiers accept ASCII characters only and are case-sensitive. The language has no comment syntax.

## Precedence and associativity

The grammar hierarchy guarantees the correct evaluation order without additional disambiguation steps. Since `multiplicative` is nested below `additive`, `*` has higher precedence than `+` and `-`, so `a + b * 2` is interpreted as `a + (b * 2)`.

At the same precedence level, EBNF repetitions are consumed from left to right. Thus, chained expressions such as `a - b - 1` associate to the left and are equivalent to `(a - b) - 1`. There are no unary operators or parentheses within arithmetic expressions. The parentheses in the `while` rule only delimit the complete loop condition, where each side of `>` is an independent expression.

## Semantic rules and execution model

In addition to following the grammar, programs must satisfy scope, type, and numeric representation constraints:

- **Program structure:** every valid program begins with one or more `var` declarations, followed by zero or more statements. Variables cannot be declared after statements begin or inside a `while` body.
- **Declaration and visibility:** each variable can be declared only once and must exist before it is referenced in an expression or assigned a new value. This also applies inside its own initializer (for example, `var x = x + 1;` is rejected).
- **Numeric representation:** all variables store signed 64-bit two's-complement integers. Decimal source literals must be nonnegative and within `0` to `9223372036854775807` ($2^{63} - 1$). The `+`, `-`, and `*` operations preserve the 64 least significant bits of the result, and `>` compares both operands as signed integers.
- **Loop flow and return value:** a `while` block runs repeatedly while its left expression is strictly greater than its right expression. Its body may contain assignments and nested loops. Since the language has no output statements, generated code returns the final value of the program's last declared variable to the host environment.

## Limitations and unsupported constructs

Compared with a general-purpose programming language, this version intentionally excludes many features: division and modulo, parentheses for grouping subexpressions, negative numeric literals, other relational operators (`<`, `<=`, `>=`, `==`, `!=`), `if/else` conditionals, types such as `float` or `string`, user-defined functions, standard input/output, and comments. The translator rejects all such constructs during lexical, syntax, or semantic analysis, avoiding partial or silent acceptance.

## Conformance cases

The table summarizes scenarios used to validate the boundary between accepted and rejected input:

| Input | Expected result | Rule checked |
|---|---|---|
| Complete assignment example | Valid | Declarations, addition, assignment, and `while` |
| `var x = 1; x = x + 2 * 3;` | Valid | `*` precedence over `+` |
| `var x = 8; x = x - 3 - 1;` | Valid | Left associativity of `-` |
| `var x = y;` | Semantic error | Use of undeclared variable |
| `var x = 1; var x = 2;` | Semantic error | Duplicate declaration |
| `var x = 1; x = x / 2;` | Lexical error | Operator outside the language |
| `var x = 1; while (x >= 0) { x = x - 1; }` | Syntax error | Comparison operator other than `>` |
| `var x = 9223372036854775808;` | Semantic error | Literal exceeds the 64-bit limit |

## Derivation of the assignment example

In the reference program (`var a = 3; var b = 5; var c = a + b; while (c > 0) { c = c - 1; }`), the first three lines derive three `declaration` nodes, and the fourth derives a `while` statement. The expressions `3`, `5`, `a + b`, and `c - 1` fit the `expression`, `additive`, and `primary` rules, while the condition `c > 0` provides a valid expression on each side of `>`.

Semantically, all variables are declared before their first use and without duplicates. During execution, `a` and `b` receive `3` and `5`, initializing `c` to `8`. On every loop iteration, `c > 0` remains true and `c` is decremented by `1` until it reaches `0`, ending the loop and returning `0` as the final value of the last declared variable.
