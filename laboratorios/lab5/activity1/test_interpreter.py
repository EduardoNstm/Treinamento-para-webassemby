"""Unit tests for the mini arithmetic expression interpreter."""

import unittest

from interpreter import InterpreterError, evaluate, interpret, tokenize


class InterpreterTests(unittest.TestCase):
    def test_required_expressions(self) -> None:
        cases = [
            ("3 + 5 - 2", ["3", "+", "5", "-", "2"], 6),
            ("10 - 3 + 1", ["10", "-", "3", "+", "1"], 8),
            ("3 + 5 * 2", ["3", "+", "5", "*", "2"], 13),
            ("20 / 4 + 1", ["20", "/", "4", "+", "1"], 6),
        ]
        for expression, expected_tokens, expected_result in cases:
            with self.subTest(expression=expression):
                tokens, result = interpret(expression)
                self.assertEqual(tokens, expected_tokens)
                self.assertEqual(result, expected_result)

    def test_parentheses_and_extra_whitespace(self) -> None:
        tokens, result = interpret("  ( 3  + 5 ) *   2 ")
        self.assertEqual(tokens, ["(", "3", "+", "5", ")", "*", "2"])
        self.assertEqual(result, 16)

    def test_negative_numbers_and_unary_minus(self) -> None:
        self.assertEqual(interpret("-4 + 10 / 2")[1], 1)
        self.assertEqual(interpret("3 * -2")[1], -6)
        self.assertEqual(interpret("-(3 + 5)")[1], -8)

    def test_non_integer_division(self) -> None:
        self.assertEqual(interpret("7 / 2")[1], 3.5)

    def test_rejects_invalid_inputs(self) -> None:
        invalid_cases = [
            "",
            "   ",
            "3 & 2",
            "3 + * 2",
            "(3 + 5",
            "3 + 5)",
            "10 / 0",
            "3..5 + 1",
        ]
        for expression in invalid_cases:
            with self.subTest(expression=expression):
                with self.assertRaises(InterpreterError):
                    interpret(expression)

    def test_rejects_empty_token_list(self) -> None:
        with self.assertRaises(InterpreterError):
            evaluate([])

    def test_tokenize_without_spaces(self) -> None:
        self.assertEqual(tokenize("3+5*2"), ["3", "+", "5", "*", "2"])


if __name__ == "__main__":
    unittest.main()

