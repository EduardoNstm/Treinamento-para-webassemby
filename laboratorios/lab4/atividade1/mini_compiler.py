"""
Mini-Compilador de Expressões Aritméticas
Disciplina: Linguagem de Programação - Jala University
Autor: Eduardo Nascimento do Monte

Este módulo implementa as fases fundamentais de um compilador para expressões
aritméticas simples:
  1. Análise Léxica (Lexer / Tokenização)
  2. Análise Sintática (Parser / Construção da AST)
  3. Representação Intermediária (Árvore Textual e Estrutura JSON)
  4. Avaliação Semântica (Execução / Avaliação da AST)
"""

from __future__ import annotations
import json
import sys
from dataclasses import dataclass
from typing import Any, List, Optional


# ============================================================================
# FASE 1: ANÁLISE LÉXICA (LEXER)
# ============================================================================

class TokenType:
    """Tipos de tokens reconhecidos pelo analisador léxico."""
    NUMBER = "NUMBER"
    PLUS = "PLUS"
    MUL = "MUL"
    EOF = "EOF"


@dataclass
class Token:
    """Representa um elemento léxico (token) identificado na entrada."""
    type: str
    value: Any

    def __repr__(self) -> str:
        if self.type == TokenType.NUMBER:
            return f"NUM({self.value})"
        elif self.type == TokenType.PLUS:
            return "PLUS"
        elif self.type == TokenType.MUL:
            return "MUL"
        return f"EOF"


class Lexer:
    """
    Analisador Léxico:
    Converte a cadeia de caracteres do código-fonte em um fluxo de tokens.
    """

    def __init__(self, source_code: str) -> None:
        self.source_code: str = source_code
        self.position: int = 0
        self.current_char: Optional[str] = (
            self.source_code[0] if source_code else None
        )

    def advance(self) -> None:
        """Avança o ponteiro de leitura para o próximo caractere."""
        self.position += 1
        if self.position < len(self.source_code):
            self.current_char = self.source_code[self.position]
        else:
            self.current_char = None

    def skip_whitespace(self) -> None:
        """Ignora espaços em branco na cadeia de entrada."""
        while self.current_char is not None and self.current_char.isspace():
            self.advance()

    def read_number(self) -> int:
        """Lê uma sequência contínua de dígitos e retorna o valor inteiro."""
        digits = []
        while self.current_char is not None and self.current_char.isdigit():
            digits.append(self.current_char)
            self.advance()
        return int("".join(digits))

    def get_next_token(self) -> Token:
        """
        Retorna o próximo token identificado na cadeia de entrada.
        """
        while self.current_char is not None:
            if self.current_char.isspace():
                self.skip_whitespace()
                continue

            if self.current_char.isdigit():
                return Token(TokenType.NUMBER, self.read_number())

            if self.current_char == "+":
                self.advance()
                return Token(TokenType.PLUS, "+")

            if self.current_char == "*":
                self.advance()
                return Token(TokenType.MUL, "*")

            raise ValueError(
                f"Erro Léxico: Caractere inesperado '{self.current_char}' "
                f"na posição {self.position}"
            )

        return Token(TokenType.EOF, None)

    def tokenize(self) -> List[Token]:
        """Processa toda a cadeia e retorna a lista completa de tokens."""
        tokens = []
        while True:
            token = self.get_next_token()
            if token.type == TokenType.EOF:
                break
            tokens.append(token)
        return tokens


# ============================================================================
# FASE 2: ANÁLISE SINTÁTICA (PARSER) E ESTRUTURA DA AST
# ============================================================================

class ASTNode:
    """Classe base para os nós da Árvore de Sintaxe Abstrata (AST)."""
    def to_dict(self) -> dict[str, Any]:
        """Converte o nó em um dicionário para serialização em JSON."""
        raise NotImplementedError

    def to_tree_str(self, prefix: str = "", is_left: bool = True) -> str:
        """Retorna uma representação visual hierárquica em árvore."""
        raise NotImplementedError

    def evaluate(self) -> int:
        """Avalia semanticamente o valor do nó."""
        raise NotImplementedError


class NumberNode(ASTNode):
    """Nó folha representando um literal numérico."""

    def __init__(self, value: int) -> None:
        self.value: int = value

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": "Number",
            "value": self.value
        }

    def to_tree_str(self, prefix: str = "", is_left: bool = True) -> str:
        branch = "├── " if is_left else "└── "
        return f"{prefix}{branch}{self.value}\n"

    def evaluate(self) -> int:
        return self.value

    def __repr__(self) -> str:
        return f"NumberNode({self.value})"


class BinOpNode(ASTNode):
    """Nó interno representando uma operação binária (ex: +, *)."""

    def __init__(self, left: ASTNode, op: Token, right: ASTNode) -> None:
        self.left: ASTNode = left
        self.op: Token = op
        self.right: ASTNode = right

    def to_dict(self) -> dict[str, Any]:
        type_name = "Add" if self.op.type == TokenType.PLUS else "Multiply"
        return {
            "type": type_name,
            "left": self.left.to_dict(),
            "right": self.right.to_dict()
        }

    def to_tree_str(self, prefix: str = "", is_left: bool = True) -> str:
        # Formato visual com caracteres de árvore padrão (├── e └──)
        op_symbol = "+" if self.op.type == TokenType.PLUS else "*"
        lines = []
        if not prefix:
            # Nó raiz
            lines.append(f"({op_symbol})\n")
            lines.append(self.left.to_tree_str(prefix + "├── ", is_left=False))
            lines.append(self.right.to_tree_str(prefix + "└── ", is_left=False))
        else:
            branch = "├── " if is_left else "└── "
            lines.append(f"{prefix}{branch}({op_symbol})\n")
            child_prefix = prefix + ("│   " if is_left else "    ")
            lines.append(self.left.to_tree_str(child_prefix, is_left=True))
            lines.append(self.right.to_tree_str(child_prefix, is_left=False))
        return "".join(lines)

    def evaluate(self) -> int:
        if self.op.type == TokenType.PLUS:
            return self.left.evaluate() + self.right.evaluate()
        elif self.op.type == TokenType.MUL:
            return self.left.evaluate() * self.right.evaluate()
        raise ValueError(f"Operador desconhecido: {self.op}")

    def __repr__(self) -> str:
        return f"BinOpNode(left={self.left}, op={self.op}, right={self.right})"


class Parser:
    """
    Analisador Sintático:
    Constrói a Árvore de Sintaxe Abstrata (AST) a partir do fluxo de tokens.
    Gramática utilizada com regras de precedência (Multiplicação precede Adição):
      Expr   -> Term ((PLUS) Term)*
      Term   -> Factor ((MUL) Factor)*
      Factor -> NUMBER
    """

    def __init__(self, tokens: List[Token]) -> None:
        self.tokens: List[Token] = tokens
        self.position: int = 0
        self.current_token: Token = (
            self.tokens[0] if tokens else Token(TokenType.EOF, None)
        )

    def advance(self) -> None:
        """Avança para o próximo token da lista."""
        self.position += 1
        if self.position < len(self.tokens):
            self.current_token = self.tokens[self.position]
        else:
            self.current_token = Token(TokenType.EOF, None)

    def eat(self, token_type: str) -> None:
        """Consome o token atual caso corresponda ao tipo esperado."""
        if self.current_token.type == token_type:
            self.advance()
        else:
            raise SyntaxError(
                f"Erro Sintático: Esperado token '{token_type}', "
                f"mas obtido '{self.current_token.type}'"
            )

    def factor(self) -> ASTNode:
        """
        Regra: Factor -> NUMBER
        Retorna um nó de número.
        """
        token = self.current_token
        if token.type == TokenType.NUMBER:
            self.eat(TokenType.NUMBER)
            return NumberNode(token.value)
        raise SyntaxError(
            f"Erro Sintático: Fator inválido. Token inesperado: {token}"
        )

    def term(self) -> ASTNode:
        """
        Regra: Term -> Factor ((MUL) Factor)*
        Lida com operadores de maior precedência (*).
        """
        node = self.factor()

        while self.current_token.type == TokenType.MUL:
            token = self.current_token
            self.eat(TokenType.MUL)
            node = BinOpNode(left=node, op=token, right=self.factor())

        return node

    def expr(self) -> ASTNode:
        """
        Regra: Expr -> Term ((PLUS) Term)*
        Lida com operadores de menor precedência (+).
        """
        node = self.term()

        while self.current_token.type == TokenType.PLUS:
            token = self.current_token
            self.eat(TokenType.PLUS)
            node = BinOpNode(left=node, op=token, right=self.term())

        return node

    def parse(self) -> ASTNode:
        """Ponto de entrada do parser. Constrói e retorna a AST completa."""
        if not self.tokens:
            raise ValueError("Nenhum token para analisar.")
        tree = self.expr()
        if self.current_token.type != TokenType.EOF:
            raise SyntaxError(
                f"Erro Sintático: Tokens restantes não consumidos: "
                f"{self.current_token}"
            )
        return tree


# ============================================================================
# PIPELINE COMPLETO DO COMPILADOR E EXECUÇÃO
# ============================================================================

def compile_expression(expression: str) -> tuple[List[Token], ASTNode, str, int]:
    """
    Executa o pipeline completo:
    1. Lexing -> 2. Parsing -> 3. Representação Intermediária -> 4. Avaliação
    """
    # 1. Lexer
    lexer = Lexer(expression)
    tokens = lexer.tokenize()

    # 2. Parser
    parser = Parser(tokens)
    ast = parser.parse()

    # 3. Representação intermediária em JSON
    ir_json = json.dumps(ast.to_dict(), indent=2)

    # 4. Avaliação semântica
    result = ast.evaluate()

    return tokens, ast, ir_json, result


def format_tree_display(ast: ASTNode) -> str:
    """Gera a árvore sintática formatada exatamente como no enunciado."""
    # Para 2+3*5:
    # (+)
    # ├── 2
    # └── (*)
    #    ├── 3
    #    └── 5
    if isinstance(ast, BinOpNode):
        op_sym = "+" if ast.op.type == TokenType.PLUS else "*"
        lines = [f"({op_sym})"]
        
        # Subárvore esquerda
        if isinstance(ast.left, NumberNode):
            lines.append(f"├── {ast.left.value}")
        else:
            left_str = ast.left.to_tree_str("├── ")
            lines.append(left_str.rstrip())

        # Subárvore direita
        if isinstance(ast.right, NumberNode):
            lines.append(f"└── {ast.right.value}")
        elif isinstance(ast.right, BinOpNode):
            right_op = "+" if ast.right.op.type == TokenType.PLUS else "*"
            lines.append(f"└── ({right_op})")
            if isinstance(ast.right.left, NumberNode):
                lines.append(f"   ├── {ast.right.left.value}")
            if isinstance(ast.right.right, NumberNode):
                lines.append(f"   └── {ast.right.right.value}")
        return "\n".join(lines)
    return str(ast)


def main() -> None:
    """Função principal de demonstração."""
    input_expression = sys.argv[1] if len(sys.argv) > 1 else "2+3*5"

    print("==================================================")
    print("      MINI-COMPILADOR DE EXPRESSÕES ARITMÉTICAS   ")
    print("==================================================")
    print(f"Expressão de entrada: {input_expression}\n")

    # Pipeline
    tokens, ast, ir_json, result = compile_expression(input_expression)

    # Saída da Análise Léxica
    print("--- 1. Análise Léxica (Tokens) ---")
    tokens_repr = "[" + ", ".join(repr(t) for t in tokens) + "]"
    print(tokens_repr)
    print()

    # Saída da Análise Sintática
    print("--- 2. Análise Sintática (Árvore de Sintaxe - AST) ---")
    tree_view = format_tree_display(ast)
    print(tree_view)
    print()

    # Saída da Representação Intermediária (JSON)
    print("--- 3. Representação Intermediária (JSON) ---")
    print(ir_json)
    print()

    # Avaliação Semântica
    print("--- 4. Avaliação Semântica (Resultado) ---")
    print(f"Resultado computado: {result}")
    print("==================================================")


if __name__ == "__main__":
    main()

