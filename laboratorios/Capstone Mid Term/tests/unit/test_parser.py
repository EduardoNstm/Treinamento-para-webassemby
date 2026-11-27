import unittest

from mini_compiler.ast_nodes import BinaryExpression, While
from mini_compiler.parser import ParseError, parse


class ParserTests(unittest.TestCase):
    def test_parses_program_from_assignment(self):
        program = parse(
            "var a=3; var b=5; var c=a+b; while(c>0){c=c-1;}"
        )
        self.assertEqual([item.name for item in program.declarations], ["a", "b", "c"])
        self.assertIsInstance(program.commands[0], While)

    def test_multiplication_has_precedence_over_addition(self):
        program = parse("var x=1; x=x+2*3;")
        expression = program.commands[0].value
        self.assertIsInstance(expression, BinaryExpression)
        self.assertEqual(expression.operator, "+")
        self.assertEqual(expression.right.operator, "*")

    def test_addition_and_subtraction_associate_left(self):
        program = parse("var x=8; x=x-3-1;")
        expression = program.commands[0].value
        self.assertEqual(expression.operator, "-")
        self.assertEqual(expression.left.operator, "-")

    def test_parses_nested_while_blocks(self):
        program = parse(
            "var x=2; var y=1; while(x>0){while(y>0){y=y-1;} x=x-1;}"
        )
        self.assertIsInstance(program.commands[0], While)
        self.assertIsInstance(program.commands[0].body[0], While)

    def test_rejects_missing_expression(self):
        with self.assertRaises(ParseError):
            parse("var x=;")

    def test_rejects_unsupported_comparator(self):
        with self.assertRaises(ParseError):
            parse("var x=1; while(x>=0){x=x-1;}")

    def test_rejects_parentheses_in_arithmetic_expression(self):
        with self.assertRaises(ParseError):
            parse("var x=(1+2);")

    def test_rejects_declaration_after_commands_or_in_loop(self):
        with self.assertRaises(ParseError):
            parse("var x=1; x=x+1; var y=2;")
        with self.assertRaises(ParseError):
            parse("var x=1; while(x>0){var y=1;}")

    def test_requires_at_least_one_declaration(self):
        with self.assertRaises(ParseError):
            parse("")


if __name__ == "__main__":
    unittest.main()
