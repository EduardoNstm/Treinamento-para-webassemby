"""Mini arithmetic expression interpreter supporting +, -, *, /, parentheses, and unary minus."""

from __future__ import annotations

import sys
from typing import Union

Number = Union[int, float]

_OPERATORS = {"+", "-", "*", "/"}


class InterpreterError(ValueError):
    """Raised when tokenization, parsing, or evaluation fails."""


def tokenize(expression: str) -> list[str]:
    """Split an arithmetic expression string into validated tokens.

    Supports multi-digit integers, decimal numbers, negative numbers,
    the four basic operators (+, -, *, /), parentheses, and arbitrary whitespace.
    """
    if not isinstance(expression, str):
        raise InterpreterError("Expression must be a string.")

    tokens: list[str] = []
    index = 0
    length = len(expression)

    while index < length:
        char = expression[index]

        # Skip whitespace characters anywhere in the expression
        if char.isspace():
            index += 1
            continue

        # Detect unary negative numbers at start, after an operator, or after '('
        is_unary_minus = (
            char == "-"
            and index + 1 < length
            and (expression[index + 1].isdigit() or expression[index + 1] == ".")
            and (not tokens or tokens[-1] in _OPERATORS or tokens[-1] == "(")
        )

        if char.isdigit() or char == "." or is_unary_minus:
            start = index
            if is_unary_minus:
                index += 1
            dot_count = 0
            digit_count = 0
            while index < length and (expression[index].isdigit() or expression[index] == "."):
                if expression[index] == ".":
                    dot_count += 1
                    if dot_count > 1:
                        raise InterpreterError(
                            f"Invalid numeric literal near position {start}."
                        )
                else:
                    digit_count += 1
                index += 1
            if digit_count == 0:
                raise InterpreterError(f"Invalid numeric literal near position {start}.")
            tokens.append(expression[start:index])
            continue

        if char in _OPERATORS or char in {"(", ")"}:
            tokens.append(char)
            index += 1
            continue

        raise InterpreterError(f"Invalid character '{char}' at position {index}.")

    if not tokens:
        raise InterpreterError("Expression cannot be empty.")

    return tokens


class _ExpressionEvaluator:
    """Recursive-descent parser and evaluator over a list of tokens."""

    def __init__(self, tokens: list[str]) -> None:
        self.tokens = tokens
        self.position = 0

    def _peek(self) -> str | None:
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return None

    def _consume(self) -> str:
        token = self.tokens[self.position]
        self.position += 1
        return token

    def evaluate(self) -> Number:
        """Evaluate the full token stream and ensure no trailing tokens remain."""
        value = self._parse_expression()
        if self._peek() is not None:
            raise InterpreterError(
                f"Unexpected token '{self._peek()}' at token index {self.position}."
            )
        return _normalize_number(value)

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

    def _parse_factor(self) -> Number:
        """Parse unary signs, parenthesized subexpressions, and numeric literals."""
        token = self._peek()
        if token is None:
            raise InterpreterError("Unexpected end of expression.")

        if token == "+":
            self._consume()
            return self._parse_factor()

        if token == "-":
            self._consume()
            return -self._parse_factor()

        if token == "(":
            self._consume()
            value = self._parse_expression()
            if self._peek() != ")":
                raise InterpreterError("Missing closing parenthesis ')'.")
            self._consume()
            return value

        if token in _OPERATORS or token == ")":
            raise InterpreterError(
                f"Unexpected token '{token}' at token index {self.position}."
            )

        self._consume()
        return _parse_number(token)


def _parse_number(token: str) -> Number:
    try:
        return float(token) if "." in token else int(token)
    except ValueError as error:
        raise InterpreterError(f"Invalid number token '{token}'.") from error


def _normalize_number(value: Number) -> Number:
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def evaluate(tokens: list[str]) -> Number:
    """Evaluate a non-empty list of arithmetic tokens respecting operator precedence."""
    if not tokens:
        raise InterpreterError("Token list cannot be empty.")
    return _ExpressionEvaluator(tokens).evaluate()


def interpret(expression: str) -> tuple[list[str], Number]:
    """Tokenize and evaluate an arithmetic expression, returning (tokens, result)."""
    tokens = tokenize(expression)
    result = evaluate(tokens)
    return tokens, result


def _run_demo_suite() -> None:
    sample_expressions = [
        "3 + 5 - 2",
        "10 - 3 + 1",
        "3 + 5 * 2",
        "20 / 4 + 1",
        "(3 + 5) * 2",
        "-4 + 10 / 2",
        "  12 - ( 3 + 2 ) * 2  ",
    ]

    print("=== Valid Expressions ===")
    for expr in sample_expressions:
        tokens, result = interpret(expr)
        print(f"Expression: {expr.strip()}")
        print(f"Tokens: {tokens}")
        print(f"Result: {result}\n")

    invalid_expressions = [
        "3 + * 2",
        "10 / 0",
        "3 & 2",
        "(3 + 5",
    ]

    print("=== Error Handling Checks ===")
    for expr in invalid_expressions:
        try:
            interpret(expr)
        except InterpreterError as error:
            print(f"Expression: {expr}")
            print(f"Error: {error}\n")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if not args:
        _run_demo_suite()
        return 0

    expression = " ".join(args)
    try:
        tokens, result = interpret(expression)
    except InterpreterError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Expression: {expression}")
    print(f"Tokens: {tokens}")
    print(f"Result: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

