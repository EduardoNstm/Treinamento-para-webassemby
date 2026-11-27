"""Immutable AST node definitions for the mini-language."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Program:
    declarations: list[Declaration]
    commands: list[Command]


@dataclass(frozen=True)
class Declaration:
    name: str
    initializer: Expression


@dataclass(frozen=True)
class Assignment:
    name: str
    value: Expression


@dataclass(frozen=True)
class While:
    left: Expression
    right: Expression
    body: list[Command]


Command = Assignment | While


@dataclass(frozen=True)
class IntegerLiteral:
    value: int


@dataclass(frozen=True)
class Variable:
    name: str


@dataclass(frozen=True)
class BinaryExpression:
    operator: str
    left: Expression
    right: Expression


Expression = IntegerLiteral | Variable | BinaryExpression
