import unittest

from mini_compiler.parser import parse
from mini_compiler.semantic import SemanticError, validate


class SemanticTests(unittest.TestCase):
    def test_accepts_declared_variables_and_assignments(self):
        validate(parse("var x=1; var y=x+2; y=y*3; while(y>0){y=y-1; }"))

    def test_rejects_use_before_declaration_in_initializer(self):
        with self.assertRaisesRegex(SemanticError, "Undeclared variable: x"):
            validate(parse("var x=x+1;"))

    def test_rejects_undeclared_assignment_target(self):
        with self.assertRaisesRegex(SemanticError, "Undeclared variable: y"):
            validate(parse("var x=1; y=2;"))

    def test_rejects_undeclared_variable_in_while_condition(self):
        with self.assertRaisesRegex(SemanticError, "Undeclared variable: y"):
            validate(parse("var x=1; while(y>0){x=x-1;}"))

    def test_rejects_duplicate_declaration(self):
        with self.assertRaisesRegex(SemanticError, "Duplicate declaration: x"):
            validate(parse("var x=1; var x=2;"))

    def test_rejects_literal_outside_signed_64_bit_range(self):
        with self.assertRaisesRegex(SemanticError, "out of range"):
            validate(parse("var x=9223372036854775808;"))


if __name__ == "__main__":
    unittest.main()
