"""Recursive-descent parser for the Capstone mini-language."""

from __future__ import annotations

from .ast_nodes import (
    Assignment,
    BinaryExpression,
    Command,
    Declaration,
    Expression,
    IntegerLiteral,
    Program,
    Variable,
    While,
)
from .lexer import Token, tokenize


class ParseError(ValueError):
    """Raised when the token stream does not follow the grammar."""


class Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.position = 0

    @property
    def current(self) -> Token:
        return self.tokens[self.position]

    def _take(self, kind: str) -> Token:
        token = self.current
        if token.kind != kind:
            found = token.value or "end of file"
            raise ParseError(
                f"Expected {kind} at line {token.line}, column {token.column}; "
                f"found {found!r}."
            )
        self.position += 1
        return token

    def parse(self) -> Program:
        declarations: list[Declaration] = []
        while self.current.kind == "VAR":
            declarations.append(self._declaration())
        if not declarations:
            token = self.current
            raise ParseError(
                f"Program must begin with at least one 'var' declaration "
                f"(line {token.line}, column {token.column})."
            )

        commands: list[Command] = []
        while self.current.kind != "EOF":
            commands.append(self._command())
        self._take("EOF")
        return Program(declarations, commands)

    def _declaration(self) -> Declaration:
        self._take("VAR")
        name = self._take("IDENT").value
        self._take("ASSIGN")
        initializer = self._expression()
        self._take("SEMICOLON")
        return Declaration(name, initializer)

    def _command(self) -> Command:
        if self.current.kind == "WHILE":
            return self._while()
        if self.current.kind == "IDENT":
            name = self._take("IDENT").value
            self._take("ASSIGN")
            value = self._expression()
            self._take("SEMICOLON")
            return Assignment(name, value)
        token = self.current
        found = token.value or "end of file"
        raise ParseError(
            f"Expected an assignment or while at line {token.line}, "
            f"column {token.column}; found {found!r}."
        )

    def _while(self) -> While:
        self._take("WHILE")
        self._take("LPAREN")
        left = self._expression()
        self._take("GT")
        right = self._expression()
        self._take("RPAREN")
        self._take("LBRACE")
        body: list[Command] = []
        while self.current.kind != "RBRACE":
            if self.current.kind == "EOF":
                token = self.current
                raise ParseError(
                    f"Unclosed while block (line {token.line}, column {token.column})."
                )
            body.append(self._command())
        self._take("RBRACE")
        return While(left, right, body)

    def _expression(self) -> Expression:
        return self._additive()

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

    def _primary(self) -> Expression:
        token = self.current
        if token.kind == "INTEGER":
            self.position += 1
            return IntegerLiteral(int(token.value))
        if token.kind == "IDENT":
            self.position += 1
            return Variable(token.value)
        found = token.value or "end of file"
        raise ParseError(
            f"Expected an integer or identifier at line {token.line}, "
            f"column {token.column}; found {found!r}."
        )


def parse(source: str) -> Program:
    return Parser(tokenize(source)).parse()
