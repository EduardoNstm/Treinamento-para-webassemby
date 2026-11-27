"""GAS AT&T code generator for Linux x86-64."""

from __future__ import annotations

from .ast_nodes import (
    Assignment,
    BinaryExpression,
    Command,
    Expression,
    IntegerLiteral,
    Program,
    Variable,
    While,
)


class CodeGenerationError(ValueError):
    """Raised when an AST cannot be represented by this backend."""


class GasCodeGenerator:
    def __init__(self, program: Program) -> None:
        self.program = program
        self.offsets = {
            declaration.name: -8 * index
            for index, declaration in enumerate(program.declarations, start=1)
        }
        self.lines: list[str] = []
        self._label_number = 0

    def generate(self) -> str:
        frame_size = ((len(self.offsets) * 8 + 15) // 16) * 16
        self.lines = [
            ".text",
            ".globl mini_program",
            ".type mini_program, @function",
            "mini_program:",
            "    pushq %rbp",
            "    movq %rsp, %rbp",
            f"    subq ${frame_size}, %rsp",
        ]

        for declaration in self.program.declarations:
            self._expression(declaration.initializer)
            self.lines.append(f"    movq %rax, {self._slot(declaration.name)}")

        self._commands(self.program.commands)

        result_name = self.program.declarations[-1].name
        self.lines.extend(
            [
                f"    movq {self._slot(result_name)}, %rax",
                "    leave",
                "    ret",
                ".size mini_program, .-mini_program",
                '.section .note.GNU-stack,"",@progbits',
            ]
        )
        return "\n".join(self.lines) + "\n"

    def _slot(self, name: str) -> str:
        try:
            return f"{self.offsets[name]}(%rbp)"
        except KeyError as error:
            raise CodeGenerationError(f"Variable has no memory slot: {name}.") from error

    def _expression(self, expression: Expression) -> None:
        if isinstance(expression, IntegerLiteral):
            self.lines.append(f"    movabsq ${expression.value}, %rax")
            return
        if isinstance(expression, Variable):
            self.lines.append(f"    movq {self._slot(expression.name)}, %rax")
            return
        if not isinstance(expression, BinaryExpression):
            raise CodeGenerationError(f"Unsupported expression: {type(expression).__name__}.")

        self._expression(expression.left)
        self.lines.append("    pushq %rax")
        self._expression(expression.right)
        self.lines.extend(["    movq %rax, %rcx", "    popq %rax"])
        instruction = {"+": "addq", "-": "subq", "*": "imulq"}.get(
            expression.operator
        )
        if instruction is None:
            raise CodeGenerationError(f"Unsupported operator: {expression.operator}.")
        self.lines.append(f"    {instruction} %rcx, %rax")

    def _commands(self, commands: list[Command]) -> None:
        for command in commands:
            if isinstance(command, Assignment):
                self._expression(command.value)
                self.lines.append(f"    movq %rax, {self._slot(command.name)}")
            elif isinstance(command, While):
                self._while(command)
            else:
                raise CodeGenerationError(f"Comando sem suporte: {type(command).__name__}.")

    def _while(self, command: While) -> None:
        label_number = self._label_number
        self._label_number += 1
        start_label = f".Lwhile_start_{label_number}"
        end_label = f".Lwhile_end_{label_number}"

        self.lines.append(f"{start_label}:")
        self._expression(command.left)
        self.lines.append("    pushq %rax")
        self._expression(command.right)
        self.lines.extend(
            [
                "    movq %rax, %rcx",
                "    popq %rax",
                "    cmpq %rcx, %rax",
                f"    jle {end_label}",
            ]
        )
        self._commands(command.body)
        self.lines.extend([f"    jmp {start_label}", f"{end_label}:"])


def generate_assembly(program: Program) -> str:
    return GasCodeGenerator(program).generate()
