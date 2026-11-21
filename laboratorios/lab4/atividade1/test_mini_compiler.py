"""
Testes Unitários para o Mini-Compilador
Disciplina: Linguagem de Programação - Jala University
Autor: Eduardo Nascimento do Monte
"""

import unittest
from mini_compiler import Lexer, Parser, TokenType, compile_expression


class TestMiniCompiler(unittest.TestCase):

    def test_lexer_single_expression(self):
        """Valida a tokenização da expressão canônica '2+3*5'."""
        lexer = Lexer("2+3*5")
        tokens = lexer.tokenize()
        expected = [
            (TokenType.NUMBER, 2),
            (TokenType.PLUS, "+"),
            (TokenType.NUMBER, 3),
            (TokenType.MUL, "*"),
            (TokenType.NUMBER, 5),
        ]
        self.assertEqual(len(tokens), len(expected))
        for token, (exp_type, exp_val) in zip(tokens, expected):
            self.assertEqual(token.type, exp_type)
            self.assertEqual(token.value, exp_val)

    def test_lexer_with_spaces_and_multidigit(self):
        """Valida tokenização com espaços e números de múltiplos dígitos."""
        lexer = Lexer("  12   +   450  *  3 ")
        tokens = lexer.tokenize()
        self.assertEqual([t.value for t in tokens], [12, "+", 450, "*", 3])

    def test_lexer_invalid_character(self):
        """Valida que caracteres inválidos disparam erro léxico."""
        lexer = Lexer("2 + a * 3")
        with self.assertRaises(ValueError):
            lexer.tokenize()

    def test_parser_operator_precedence(self):
        """
        Valida se a precedência de operadores foi respeitada:
        Em '2+3*5', a multiplicação deve ser avaliada antes da soma.
        Logo, a raiz da AST deve ser '+' com a subárvore '*' à direita.
        """
        tokens, ast, ir_json, result = compile_expression("2+3*5")
        self.assertEqual(result, 17)
        d = ast.to_dict()
        self.assertEqual(d["type"], "Add")
        self.assertEqual(d["left"]["type"], "Number")
        self.assertEqual(d["left"]["value"], 2)
        self.assertEqual(d["right"]["type"], "Multiply")
        self.assertEqual(d["right"]["left"]["value"], 3)
        self.assertEqual(d["right"]["right"]["value"], 5)

    def test_parser_multiplication_first(self):
        """Valida expressão com multiplicação à esquerda: '2*3+5' -> 11."""
        tokens, ast, ir_json, result = compile_expression("2*3+5")
        self.assertEqual(result, 11)
        d = ast.to_dict()
        self.assertEqual(d["type"], "Add")
        self.assertEqual(d["left"]["type"], "Multiply")
        self.assertEqual(d["right"]["type"], "Number")

    def test_parser_chained_operations(self):
        """Valida expressões encadeadas: '2+3+4' -> 9 e '2*3*4' -> 24."""
        _, _, _, res1 = compile_expression("2+3+4")
        self.assertEqual(res1, 9)
        _, _, _, res2 = compile_expression("2*3*4")
        self.assertEqual(res2, 24)

    def test_syntax_error_consecutive_operators(self):
        """Valida erro sintático quando há operadores consecutivos inválidos."""
        with self.assertRaises(SyntaxError):
            compile_expression("2++3")


if __name__ == "__main__":
    unittest.main()

