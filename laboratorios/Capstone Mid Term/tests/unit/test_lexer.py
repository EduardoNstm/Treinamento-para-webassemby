import unittest

from mini_compiler.lexer import LexError, tokenize


class LexerTests(unittest.TestCase):
    def test_tokenizes_keywords_identifiers_and_operators(self):
        tokens = tokenize("var total = 3 + 4 * 2; while (total > 0) { total = total - 1; }")
        self.assertEqual(
            [token.kind for token in tokens],
            [
                "VAR", "IDENT", "ASSIGN", "INTEGER", "PLUS", "INTEGER", "STAR",
                "INTEGER", "SEMICOLON", "WHILE", "LPAREN", "IDENT", "GT",
                "INTEGER", "RPAREN", "LBRACE", "IDENT", "ASSIGN", "IDENT",
                "MINUS", "INTEGER", "SEMICOLON", "RBRACE", "EOF",
            ],
        )

    def test_tracks_line_and_column(self):
        tokens = tokenize("var x=1;\nwhile(x>0){}")
        while_token = next(token for token in tokens if token.kind == "WHILE")
        self.assertEqual((while_token.line, while_token.column), (2, 1))

    def test_rejects_character_outside_language(self):
        with self.assertRaisesRegex(LexError, "Invalid character"):
            tokenize("var x = 2 / 1;")

    def test_rejects_non_ascii_identifier(self):
        with self.assertRaises(LexError):
            tokenize("var π = 1;")


if __name__ == "__main__":
    unittest.main()
