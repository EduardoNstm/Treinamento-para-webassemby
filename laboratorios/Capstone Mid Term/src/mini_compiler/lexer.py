"""Tokenizer for the Capstone mini-language."""

from __future__ import annotations

from dataclasses import dataclass


class LexError(ValueError):
    """Raised when the source contains a character outside the language."""


@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    line: int
    column: int


_KEYWORDS = {"var": "VAR", "while": "WHILE"}
_SINGLE_CHAR_TOKENS = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "STAR",
    "=": "ASSIGN",
    ";": "SEMICOLON",
    "(": "LPAREN",
    ")": "RPAREN",
    "{": "LBRACE",
    "}": "RBRACE",
    ">": "GT",
}


def tokenize(source: str) -> list[Token]:
    tokens: list[Token] = []
    index = 0
    line = 1
    column = 1

    while index < len(source):
        char = source[index]
        if char in " \t\r\n":
            if char == "\n":
                line += 1
                column = 1
            else:
                column += 1
            index += 1
            continue

        start_line, start_column = line, column
        if char.isascii() and (char.isalpha() or char == "_"):
            end = index + 1
            while end < len(source):
                current = source[end]
                if not (current.isascii() and (current.isalnum() or current == "_")):
                    break
                end += 1
            value = source[index:end]
            tokens.append(Token(_KEYWORDS.get(value, "IDENT"), value, line, column))
            column += end - index
            index = end
            continue

        if char.isascii() and char.isdigit():
            end = index + 1
            while end < len(source) and source[end].isascii() and source[end].isdigit():
                end += 1
            value = source[index:end]
            tokens.append(Token("INTEGER", value, line, column))
            column += end - index
            index = end
            continue

        kind = _SINGLE_CHAR_TOKENS.get(char)
        if kind is None:
            raise LexError(f"Invalid character {char!r} at line {line}, column {column}.")
        tokens.append(Token(kind, char, start_line, start_column))
        index += 1
        column += 1

    tokens.append(Token("EOF", "", line, column))
    return tokens
