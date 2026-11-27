"""Semantic checks for declarations, identifiers, and integer literals."""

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


MAX_INTEGER = (1 << 63) - 1


class SemanticError(ValueError):
    """Raised when a syntactically valid program violates language rules."""


def _check_expression(expression: Expression, declared: set[str]) -> None:
    if isinstance(expression, IntegerLiteral):
        if expression.value > MAX_INTEGER:
            raise SemanticError(
                f"Integer literal out of range: {expression.value}."
            )
    elif isinstance(expression, Variable):
        if expression.name not in declared:
            raise SemanticError(f"Undeclared variable: {expression.name}.")
    elif isinstance(expression, BinaryExpression):
        _check_expression(expression.left, declared)
        _check_expression(expression.right, declared)


def _check_commands(commands: list[Command], declared: set[str]) -> None:
    for command in commands:
        if isinstance(command, Assignment):
            if command.name not in declared:
                raise SemanticError(f"Undeclared variable: {command.name}.")
            _check_expression(command.value, declared)
        elif isinstance(command, While):
            _check_expression(command.left, declared)
            _check_expression(command.right, declared)
            _check_commands(command.body, declared)


def validate(program: Program) -> None:
    declared: set[str] = set()
    for declaration in program.declarations:
        if declaration.name in declared:
            raise SemanticError(f"Duplicate declaration: {declaration.name}.")
        _check_expression(declaration.initializer, declared)
        declared.add(declaration.name)
    _check_commands(program.commands, declared)
