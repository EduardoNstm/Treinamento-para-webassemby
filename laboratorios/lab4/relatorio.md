# JALA UNIVERSITY

## SOFTWARE ENGINEERING

### LINGUAGEM DE PROGRAMAÇÃO

**EDUARDO NASCIMENTO DO MONTE**

**LABORATÓRIO 4 — CONSTRUÇÃO DE MINI-COMPILADOR E MICROBENCHMARK JIT VS. AOT**

---

## SUMÁRIO

1. [Atividade #1 — Construção de Mini-Compilador](#atividade-1--construcao-de-mini-compilador)
   - 1.1 [Objetivo e Metodologia](#11-objetivo-e-metodologia)
   - 1.2 [Fundamentação Teórica: Fases da Compilação e Gramática Formal](#12-fundamentacao-teorica-fases-da-compilacao-e-gramatica-formal)
   - 1.3 [Modelagem Arquitetural e Implementação Técnica](#13-modelagem-arquitetural-e-implementacao-tecnica)
   - 1.4 [Resultados da Execução, Validação por Testes e Evidências Visuais](#14-resultados-da-execucao-validacao-por-testes-e-evidencias-visuais)
   - 1.5 [Análise Crítica e Reflexão sobre o Processo de Compilação](#15-analise-critica-e-reflexao-sobre-o-processo-de-compilacao)
2. [Atividade #2 — JIT vs. AOT – Microbenchmark](#atividade-2--jit-vs-aot--microbenchmark)
   - 2.1 [Objetivo e Metodologia Experimental](#21-objetivo-e-metodologia-experimental)
   - 2.2 [Implementação dos Algoritmos e Detalhes de Baixo Nível](#22-implementacao-dos-algoritmos-e-detalhes-de-baixo-nivel)
   - 2.3 [Resultados Experimentais e Evidências Visuais de Execução](#23-resultados-experimentais-e-evidencias-visuais-de-execucao)
   - 2.4 [Análise Comparativa Aprofundada: Mecânica do JIT vs. AOT](#24-analise-comparativa-aprofundada-mecanica-do-jit-vs-aot)
   - 2.5 [Conexão com Cenários Reais e Critérios Arquiteturais de Escolha](#25-conexao-com-cenarios-reais-e-criterios-arquiteturais-de-escolha)
3. [Conclusão Geral do Laboratório](#3-conclusao-geral-do-laboratorio)
4. [Estrutura de Arquivos e Reprodutibilidade](#4-estrutura-de-arquivos-e-reprodutibilidade)

---

# Atividade #1 — Construção de Mini-Compilador

## 1.1 Objetivo e Metodologia

O objetivo primordial desta atividade foi dissecar e implementar os mecanismos internos fundamentais pelos quais uma cadeia de caracteres de código-fonte de alto nível é processada, estruturada sintaticamente e traduzida em representações intermediárias e resultados computáveis.

Para concretizar essa jornada teórica de forma tangível e reproduzível, desenvolvi em **Python 3.13** um mini-compilador completo especializado na análise e avaliação de expressões aritméticas contendo números inteiros e os operadores de adição (`+`) e multiplicação (`*`).

A linguagem Python foi selecionada pela sua expressividade sintática e suporte nativo a tipos estruturados e dataclasses, permitindo modelar a hierarquia de nós da Árvore de Sintaxe Abstrata (*AST - Abstract Syntax Tree*) de forma idiomática, elegante e com tipagem estática opcional, sem dependência de geradores externos de código (como Lex/Yacc ou ANTLR).

A expressão aritmética canônica estipulada pelo enunciado para validação experimental foi:

```text
2+3*5
```

O pipeline de compilação foi projetado em quatro etapas determinísticas e estritamente desacopladas:

```
[ Código Fonte ]  -->  "2+3*5"
       │
       ▼
 [ FASE 1: LEXER ]  --> Tokenização via Scanner Linear O(N)
       │                Saída: [NUM(2), PLUS, NUM(3), MUL, NUM(5)]
       ▼
[ FASE 2: PARSER ] --> Parsing Recursivo Descendente LL(1) com Precedência
       │                Saída: Árvore de Sintaxe Abstrata (AST)
       ▼
  [ FASE 3: IR ]   --> Geração de Representação Intermediária (Texto Hierárquico + JSON)
       │                Saída: JSON serializável desacoplado da sintaxe concreta
       ▼
[ FASE 4: EVAL ]   --> Caminhamento Pós-Fixado na AST (Interpretação Semântica)
                        Saída: 17
```

---

## 1.2 Fundamentação Teórica: Fases da Compilação e Gramática Formal

A teoria clássica de compiladores (Aho, Lam, Sethi e Ullman) divide a arquitetura de um compilador em camadas de abstração progressivas, agrupadas tradicionalmente em **Front-end** (análise e validação), **Middle-end** (otimização independente de máquina sobre representação intermediária) e **Back-end** (geração de código para a arquitetura de destino).

| Fase da Compilação | Entrada do Estágio | Saída Estruturada | Função Teórica e Mecanismo |
|---|---|---|---|
| **Análise Léxica (*Scanning / Lexing*)** | Cadeia de caracteres brutos (código-fonte) | Fluxo ordenado de unidades atômicas (*Tokens*) | Identifica lexemas válidos segundo expressões regulares, descarta delimitadores neutros (espaços em branco, quebras de linha) e categoriza literais e operadores, detectando erros de símbolos ilegais. |
| **Análise Sintática (*Parsing*)** | Fluxo linear de tokens | Árvore de Sintaxe Abstrata (*AST*) | Valida se a ordem dos tokens obedece às regras de uma Gramática Livre de Contexto (CFG), estabelecendo relações de precedência, escopo e associatividade. |
| **Representação Intermediária (*IR*)** | Árvore de Sintaxe Abstrata (*AST*) | Estrutura Intermediária canônica (JSON / Quadruplas / SSA) | Desvincula o programa da sintaxe textual original e da arquitetura do hardware, servindo como base estável para análises e otimizações. |
| **Avaliação Semântica / Backend** | Representação Intermediária | Execução direta ou Emissão de Código de Máquina | Percorre a estrutura intermediária para computar valores em tempo de execução ou traduzir as instruções para assembly/bytecode (ex: x86-64, ARM, JVM). |

### Formalização da Gramática Livre de Contexto (CFG) em EBNF

Para que uma expressão aritmética sem parênteses explícitos como `2+3*5` seja interpretada com rigor matemático — computando $2 + (3 \times 5) = 17$ em vez de $(2 + 3) \times 5 = 25$ —, a gramática livre de contexto deve incorporar a precedência de operadores diretamente na sua estrutura hierárquica.

A gramática implementada foi formalizada em notação EBNF (*Extended Backus-Naur Form*):

$$\begin{aligned}
\text{Expr}   &\rightarrow \text{Term} \ \{ \ (\text{PLUS}) \ \text{Term} \ \} \\
\text{Term}   &\rightarrow \text{Factor} \ \{ \ (\text{MUL}) \ \text{Factor} \ \} \\
\text{Factor} &\rightarrow \text{NUMBER}
\end{aligned}$$

**Propriedades Formais da Gramática:**
1. **Ausência de Ambiguidade:** Cada expressão válida admite uma e apenas uma árvore de derivação sintática.
2. **Estratificação de Precedência:** Como `Term` está em um nível gramatical mais profundo que `Expr`, o operador de multiplicação (`*`) é consumido e associado aos seus operandos antes que o operador de adição (`+`) feche o nó pai.
3. **Associatividade à Esquerda:** Os laços iterativos `while` nos métodos `expr()` e `term()` garantem que operações de mesma precedência encadeadas (como `2+3+4` ou `2*3*4`) sejam agrupadas da esquerda para a direita, gerando árvores estritamente balanceadas à esquerda: $((2 + 3) + 4)$.

---

## 1.3 Modelagem Arquitetural e Implementação Técnica

O código-fonte completo está localizado em [`atividade1/mini_compiler.py`](atividade1/mini_compiler.py). A tabela a seguir detalha a decomposição de responsabilidades das classes e métodos desenvolvidos:

| Componente | Tipo Estrutural | Complexidade | Responsabilidade Técnica |
|---|---|---|---|
| `TokenType` e `Token` | Enum e Dataclass | $O(1)$ | Define os símbolos léxicos da linguagem: `NUMBER`, `PLUS`, `MUL` e `EOF`. Cada token carrega seu tipo e valor semântico. |
| `Lexer` | Classe Analisadora | $O(N)$ temporal | Percorre a cadeia de entrada caractere a caractere mantendo um ponteiro de leitura (`position`) e o caractere corrente (`current_char`). Contém métodos especializados: `advance()`, `skip_whitespace()`, `read_number()` e `get_next_token()`. |
| `ASTNode` | Classe Base Abstrata | — | Define o contrato de interface para os nós da árvore: `to_dict()` para serialização JSON, `to_tree_str()` para visualização gráfica textual e `evaluate()` para execução semântica. |
| `NumberNode` | Nó Folha da AST | $O(1)$ | Armazena o valor inteiro atômico. Seu método `evaluate()` retorna o próprio valor numérico. |
| `BinOpNode` | Nó Interno da AST | $O(1)$ | Modela uma operação binária. Armazena referências para a subárvore esquerda (`left: ASTNode`), o operador (`op: Token`) e a subárvore direita (`right: ASTNode`). |
| `Parser` | Analisador Descendente | $O(N)$ temporal | Analisador preditivo recursivo descendente com *lookahead* de 1 token ($LL(1)$). Consome tokens através do método `eat(token_type)`, disparando erro sintático caso encontre um token inesperado. |
| `compile_expression` | Função Coordenadora | $O(N)$ total | Orquestra a execução completa das quatro fases em sequência e encapsula o tratamento de exceções. |

### Detalhe do Algoritmo do Parser

O núcleo do parser implementa a recursão mútua das regras gramaticais:

```python
def factor(self) -> ASTNode:
    """Consome um fator atômico: Factor -> NUMBER"""
    token = self.current_token
    if token.type == TokenType.NUMBER:
        self.eat(TokenType.NUMBER)
        return NumberNode(token.value)
    raise SyntaxError(f"Erro Sintático: Esperado número, obtido {token}")

def term(self) -> ASTNode:
    """Consome fatores encadeados por multiplicação: Term -> Factor (MUL Factor)*"""
    node = self.factor()
    while self.current_token.type == TokenType.MUL:
        token = self.current_token
        self.eat(TokenType.MUL)
        node = BinOpNode(left=node, op=token, right=self.factor())
    return node

def expr(self) -> ASTNode:
    """Consome termos encadeados por adição: Expr -> Term (PLUS Term)*"""
    node = self.term()
    while self.current_token.type == TokenType.PLUS:
        token = self.current_token
        self.eat(TokenType.PLUS)
        node = BinOpNode(left=node, op=token, right=self.term())
    return node
```

Ao processar `2+3*5`:
1. `expr()` invoca `term()`.
2. `term()` invoca `factor()`, consumindo o token `NUM(2)` e criando um `NumberNode(2)`.
3. `term()` verifica se o próximo token é `*`. Como é `+`, `term()` retorna `NumberNode(2)` para `expr()`.
4. `expr()` detecta o operador `+`, consome-o via `eat(PLUS)` e invoca um novo `term()` para construir o operando direito.
5. O segundo `term()` consome `NUM(3)` via `factor()`, detecta o token `*`, consome-o e invoca `factor()` novamente para consumir `NUM(5)`. Ele monta o nó `BinOpNode(left=3, op=*, right=5)`.
6. Por fim, `expr()` recebe essa subárvore e constrói o nó raiz `BinOpNode(left=2, op=+, right=MultiplyNode(3, 5))`.

A precedência de operadores emerge naturalmente da ordem de aninhamento dos métodos, sem necessidade de tabelas de precedência complexas.

---

## 1.4 Resultados da Execução, Validação por Testes e Evidências Visuais

### 1. Fluxo de Tokens Gerado pelo Lexer
A análise léxica converteu os 5 caracteres da entrada na lista ordenada de 5 tokens fortemente tipados:
```text
[NUM(2), PLUS, NUM(3), MUL, NUM(5)]
```

### 2. Árvore de Sintaxe Abstrata (Representação Textual Formatada)
A estrutura em árvore gerada visualmente evidencia a hierarquia semântica: a raiz realiza a soma e seu filho direito encapsula o produto prioritário:
```text
(+)
├── 2
└── (*)
   ├── 3
   └── 5
```

### 3. Representação Intermediária em Formato JSON Padronizado
O método `to_dict()` serializado em JSON explicita os tipos estruturados dos nós e seus relacionamentos:
```json
{
  "type": "Add",
  "left": {
    "type": "Number",
    "value": 2
  },
  "right": {
    "type": "Multiply",
    "left": {
      "type": "Number",
      "value": 3
    },
    "right": {
      "type": "Number",
      "value": 5
    }
  }
}
```

### 4. Avaliação Semântica (Caminhamento em Pós-Ordem)
O avaliador percorre a árvore em pós-ordem (*Post-order Traversal*):
- Visita o filho esquerdo da raiz: $2$.
- Visita o filho direito da raiz (subárvore `Multiply`):
  - Visita o filho esquerdo: $3$.
  - Visita o filho direito: $5$.
  - Executa a operação: $3 \times 5 = 15$.
- Executa a operação da raiz: $2 + 15 = 17$.

---

### Evidências Visuais da Execução (Prints do Terminal)

Abaixo estão os prints reais da execução capturados no terminal Linux:

**1. Execução do pipeline completo com a expressão `2+3*5`:**
![Print do terminal executando o mini-compilador](atividade1/evidencias/print-terminal-mini-compiler.png)

**2. Execução da suíte de testes unitários automatizados (7 casos de teste aprovados):**
![Print do terminal executando os testes unitários](atividade1/evidencias/print-terminal-testes.png)

A suíte de testes implementada em [`atividade1/test_mini_compiler.py`](atividade1/test_mini_compiler.py) valida:
- `test_lexer_single_expression`: integridade dos tokens na expressão canônica.
- `test_lexer_with_spaces_and_multidigit`: resiliência a espaços em branco arbitrários e suporte a números com múltiplos dígitos (ex: `12 + 450 * 3`).
- `test_lexer_invalid_character`: tratamento e disparo de `ValueError` ao encontrar símbolos desconhecidos (ex: letras ou caracteres especiais não permitidos).
- `test_parser_operator_precedence`: validação de que a raiz é `+` em `2+3*5`.
- `test_parser_multiplication_first`: validação de que a raiz continua sendo `+` quando a multiplicação vem à esquerda em `2*3+5` (resultado $11$).
- `test_parser_chained_operations`: validação de operadores encadeados com associatividade à esquerda (`2+3+4 = 9` e `2*3*4 = 24`).
- `test_syntax_error_consecutive_operators`: validação de disparo de `SyntaxError` ao detectar operadores consecutivos inválidos (ex: `2++3`).

---

## 1.5 Análise Crítica e Reflexão sobre o Processo de Compilação

### Relação entre Código-Fonte, Parsing e Representação Intermediária

Um arquivo de código-fonte nada mais é do que um array unidimensional de bytes codificados em UTF-8. Para um sistema computacional, a sequência de caracteres `'2', '+', '3', '*', '5'` carece totalmente de semântica relacional ou hierárquica. Não há nada no caractere `*` que force fisicamente o processador a executá-lo antes do caractere `+`.

É o **analisador sintático (Parser)** que projeta significado conceitual sobre esse fluxo plano de tokens, convertendo uma lista linear de símbolos em um grafo acíclico direcionado hierárquico (a AST). 

Uma vez construída a árvore, a geração da **Representação Intermediária (IR)** (neste laboratório modelada pela estrutura JSON) cumpre o papel de desvincular a lógica do programa das peculiaridades sintáticas da linguagem de origem. É sobre a representação intermediária que otimizações modernas são executadas — por exemplo, a técnica de **Dobra de Constantes (*Constant Folding*)**, onde um compilador substitui em tempo de compilação o nó `Multiply(3, 5)` diretamente pelo nó atômico `Number(15)`, simplificando a árvore para `Add(2, 15) -> 17` antes mesmo de gerar qualquer instrução de máquina.

### Comparativo Técnico: Mini-Compilador Didático vs. Compilador de Produção

| Dimensão Técnica | Mini-Compilador Desenvolvido | Compilador Industrial (ex: Clang/LLVM, GCC) |
|---|---|---|
| **Gramática e Escopo** | Gramática $LL(1)$ estritamente restrita a expressões aritméticas simples com inteiros (`+`, `*`). | Gramáticas complexas e gigantescas (ISO C++, Rust, Swift) cobrindo controle de fluxo, ponteiros, templates, concorrência, tipos compostos e macros. |
| **Scanner Léxico** | Loop `while` com inspeção direta de caracteres (`isdigit()`, `isspace()`). | Autômatos Finitos Determinísticos (DFA) gerados por ferramentas como Flex/Lex ou scanners altamente vetorizados com instruções SIMD e lookahead arbitrário. |
| **Análise Semântica** | Tipagem implícita direta em Python. | Tabelas de símbolos multicamadas, checagem estática rigorosa de tipos, inferência de tipos, resolução de sobrecarga, análise de tempo de vida de variáveis e *borrow checking* (em Rust). |
| **Otimizador (Middle-end)** | Nenhum estágio de transformação intermediária. | Dezenas de passes de otimização sobre representação em formato SSA (*Static Single Assignment*): eliminação de código morto (*DCE*), propagação de constantes, vetorização automática, inlining e desenrolamento de loops. |
| **Emissão de Código (Backend)** | Interpretador que percorre a árvore em memória. | Gerador de código de máquina nativo para múltiplas arquiteturas de hardware (x86_64, AArch64, RISC-V), com alocação ótima de registradores via coloração de grafos de Chaitin e alinhamento de cache. |

### Vantagens do Desacoplamento da Arquitetura em Fases

1. **Separação de Responsabilidades (*Separation of Concerns*):** Se decidirmos suportar números em formato hexadecimal (ex: `0x1F`) ou literais de ponto flutuante, a alteração limita-se estritamente ao método `read_number()` do `Lexer`. O parser, a árvore, o JSON e o avaliador permanecem 100% inalterados.
2. **Resolução da Explosão Combinatória ($M \times N \rightarrow M + N$):** Em compiladores corporativos modernos (notadamente o projeto LLVM), múltiplos *front-ends* (Clang para C/C++, Rustc para Rust, Swift, Kotlin Native) compilam suas linguagens para uma representação intermediária comum (LLVM IR). A partir desse ponto, um único conjunto de otimizadores e back-ends (x86, ARM, WebAssembly, RISC-V) atende a todas as linguagens. Isso reduz a complexidade de construir $M$ linguagens para $N$ processadores de $M \times N$ compiladores isolados para $M + N$ módulos integrados.
3. **Isolamento de Erros e Testabilidade:** Cada fase possui contratos de entrada e saída claramente demarcados, permitindo testes de unidade isolados para o Lexer, para o Parser e para a Árvore de Execução.

---

# Atividade #2 — JIT vs. AOT – Microbenchmark

## 2.1 Objetivo e Metodologia Experimental

O objetivo desta atividade foi investigar e quantificar empiricamente as diferenças fundamentais de desempenho, latência de inicialização e comportamento dinâmico de execução entre os dois paradigmas de compilação dominantes na computação moderna:
- **Compilação Ahead-Of-Time (AOT):** onde o código-fonte de alto nível é totalmente traduzido e otimizado para instruções binárias de máquina nativas do processador antes da execução.
- **Compilação Just-In-Time (JIT):** onde o código-fonte é inicialmente traduzido para uma representação intermediária portátil (*bytecode*) e, em tempo de execução, uma máquina virtual monitora ativamente o fluxo de execução, identificando seções críticas e compilando-as dinamicamente para código nativo otimizado.

### O Algoritmo do Experimento
O teste utilizou o algoritmo de cálculo iterativo de Fibonacci para $n = 40$ (resultado esperado e verificado em ambos os ambientes: $102.334.155$):

$$\begin{aligned}
F_0 &= 0, \quad F_1 = 1 \\
F_i &= F_{i-1} + F_{i-2} \quad \text{para } i \in [2, 40]
\end{aligned}$$

### Ambientes e Ferramental Tecnológico
- **Ambiente AOT:** Linguagem C (padrão C99) compilada nativamente pelo **GCC 14.2.0** no Linux x86_64 com a flag de otimização de nível industrial `-O2` (`gcc -O2 fibonacci.c -o fibonacci`).
- **Ambiente JIT:** Linguagem Java (bytecode padrão) executada sobre a máquina virtual **OpenJDK 21.0.13 (HotSpot 64-Bit Server VM)** com compilação em camadas (*Tiered Compilation*) ativada por padrão.

### Metodologia em Duas Dimensões de Medição

Como um laço de apenas 39 iterações de Fibonacci executa em frações de microssegundo no processador, uma comparação científica que isole tanto o **custo de inicialização do processo (bootstrap)** quanto o **efeito de aquecimento e compilação dinâmica (*warmup*)** exige um desenho experimental em duas dimensões controladas:

1. **Dimensão 1 — Latência de Inicialização do Processo (Execução CLI Pontual):**
   - Mede o tempo de relógio total do início ao encerramento do processo pelo comando do sistema operacional (`time ./fibonacci` vs `time java Fibonacci`).
   - Repetido por 5 rodadas consecutivas independentes para atenuar ruídos de agendamento de processos do kernel Linux.
2. **Dimensão 2 — Throughput Sustentado e Fenômeno de Aquecimento do JIT:**
   - Execução do cálculo de Fibonacci(40) em 5 lotes consecutivos de **5.000.000 de iterações por lote** dentro do mesmo processo em execução contínua.
   - Permite que a JVM atinja os limiares de acionamento de seus compiladores JIT em camadas (C1 e C2), enquanto o binário C mantém seu código estático compilado via `-O2`.

---

## 2.2 Implementação dos Algoritmos e Detalhes de Baixo Nível

Os códigos-fonte foram desenvolvidos com estrita equivalência lógica e semântica:

| Linguagem | Código-Fonte | Compilação | Mecanismo de Medição de Tempo |
|---|---|---|---|
| **C (AOT)** | [`atividade2/fibonacci.c`](atividade2/fibonacci.c) | `gcc -O2 fibonacci.c -o fibonacci` | Temporizador monotônico de alta precisão do kernel Linux via chamada `clock_gettime(CLOCK_MONOTONIC, &ts)`. |
| **Java (JIT)** | [`atividade2/Fibonacci.java`](atividade2/Fibonacci.java) | `javac Fibonacci.java` | Temporizador monotônico de alta precisão da JVM via `System.nanoTime()`. |

Para evitar que o compilador GCC ou a JVM eliminassem o laço de cálculo por considerá-lo "código morto" (*Dead Code Elimination - DCE*), o resultado foi acumulado em variáveis voláteis e exibido na saída padrão após cada lote.

O script [`atividade2/benchmark.py`](atividade2/benchmark.py) automatizou todo o processo: compilação dos códigos, disparo dos testes de tempo de parede, registro das medições e gravação dos logs consolidados.

---

## 2.3 Resultados Experimentais e Evidências Visuais de Execução

### Dimensão 1: Tempo Total de Inicialização do Processo (via time)

| Rodada de Medição | C (AOT - GCC -O2) | Java (JIT - JVM HotSpot) | Fator de Desempenho |
|---|---:|---:|---|
| **Rodada 1** | 1,87 ms | 37,32 ms | C foi 19,9x mais rápido |
| **Rodada 2** | 0,85 ms | 38,52 ms | C foi 45,3x mais rápido |
| **Rodada 3** | 1,01 ms | 46,03 ms | C foi 45,5x mais rápido |
| **Rodada 4** | 0,85 ms | 45,22 ms | C foi 53,2x mais rápido |
| **Rodada 5** | 0,93 ms | 41,87 ms | C foi 45,0x mais rápido |
| **MÉDIA FINAL** | **1,10 ms** | **41,79 ms** | **C foi ~38x mais rápido na inicialização** |

---

### Dimensão 2: Carga Computacional Sustentada e Aquecimento do JIT (5 lotes $\times$ 5.000.000 iterações)

| Lote de Execução | C (AOT - GCC -O2) | Java (JIT - JVM HotSpot) | Comportamento Observado | Estado de Otimização na JVM |
|---|---:|---:|---|---|
| **Lote 1 (Início)** | 64,42 ms | 47,24 ms | Java 17,18 ms mais rápido que C | Início em modo interpretado migrando para JIT C1 (Tier 1-3). |
| **Lote 2** | 64,15 ms | 32,81 ms | Java 31,34 ms mais rápido que C | HotSpot identifica laço crítico; compilação C2 engatilhada. |
| **Lote 3** | 55,94 ms | 35,86 ms | Java 20,08 ms mais rápido que C | Transição de código de máquina e alocação de registradores. |
| **Lote 4 (Aquecido)** | 62,27 ms | **24,24 ms** | **Java 38,03 ms mais rápido que C** | **Código totalmente otimizado pelo compilador C2 (Tier 4).** |
| **Lote 5 (Estável)** | 54,09 ms | **24,64 ms** | **Java 29,45 ms mais rápido que C** | Pico de throughput estabilizado em regime permanente. |

> **Constatação Experimental Fundamental:** Enquanto o tempo de execução do binário compilado em C permaneceu estável em torno de **54 a 64 ms** ao longo de todos os lotes, o tempo de execução em Java caiu progressivamente de **47,24 ms** no Lote 1 para **24,24 ms** no Lote 4 — uma **redução de 48,7% no tempo de processamento**. Isso comprova materialmente o fenômeno do aquecimento dinâmico do JIT.

---

### Evidências Visuais das Execuções (Prints do Terminal)

Abaixo estão os registros reais de execução capturados diretamente no terminal Linux:

**1. Medição de tempo e execução do binário compilado AOT em C (`time ./fibonacci`):**
![Print do terminal com execução AOT em C](atividade2/evidencias/print-terminal-fibonacci-c.png)

**2. Medição de tempo e execução do bytecode na JVM com JIT em Java (`time java Fibonacci`):**
![Print do terminal com execução JIT em Java](atividade2/evidencias/print-terminal-fibonacci-java.png)

**3. Execução completa do microbenchmark sob carga sustentada (`python3 benchmark.py`):**
![Print do terminal com benchmark completo](atividade2/evidencias/print-terminal-benchmark.png)

- Dados brutos de tempo de C: [`atividade2/evidencias/saida-c.txt`](atividade2/evidencias/saida-c.txt).
- Dados brutos de tempo de Java: [`atividade2/evidencias/saida-java.txt`](atividade2/evidencias/saida-java.txt).
- Relatório estatístico consolidado do microbenchmark: [`atividade2/evidencias/benchmark_resultados.txt`](atividade2/evidencias/benchmark_resultados.txt).

---

## 2.4 Análise Comparativa Aprofundada: Mecânica do JIT vs. AOT

### Por que o AOT é Muito Mais Rápido no Início?

A superioridade de **38 vezes** do binário em C na medição de inicialização pontual (1,10 ms vs. 41,79 ms) decorre da ausência de sobrecarga de inicialização de infraestrutura de runtime:

1. **Mapeamento Direto no Kernel:** O executável em C é um arquivo binário no formato ELF (`Executable and Linkable Format`) de 64 bits. Quando o usuário executa `./fibonacci`, o kernel do Linux através da chamada de sistema `execve()` cria a tabela de páginas de memória virtual do processo, mapeia as seções `.text` (código já compilado em assembly nativo) e `.rodata` diretamente na RAM, e o vinculador dinâmico (`ld-linux.so`) resolve a dependência mínima da biblioteca C padrão (`libc.so.6`). O controle da CPU salta imediatamente para o ponto de entrada `_start` e em seguida para `main()`.
2. **Custo Estrutural de Inicialização da JVM:** Ao invocar `java Fibonacci`, o sistema operacional não está executando o algoritmo de Fibonacci diretamente; ele está inicializando o processo da JVM HotSpot. A JVM precisa:
   - Alocar a memória Heap e a área de metadados (*Metaspace*).
   - Carregar e vincular dezenas de classes essenciais da biblioteca base (`java.lang.Object`, `String`, `Class`, `ClassLoader`, `System`).
   - Inicializar as threads de sistema do coletor de lixo (*Garbage Collector*) e do compilador JIT.
   - Instanciar o interpretador de bytecode e verificar a segurança dos arquivos `.class`.
   Para tarefas curtas de linha de comando, essa sobrecarga consome mais de 95% do tempo total de execução.

---

### Por que o JIT Melhora Significativamente Após Várias Execuções (*Warmup*)?

O ganho de 48,7% na performance do Java sob carga contínua é o resultado direto da **Compilação em Camadas (*Tiered Compilation*)** da HotSpot VM, que opera em quatro níveis progressivos:

```
                  ARQUITETURA DE COMPILAÇÃO EM CAMADAS (HOTSPOT JVM)
                  
 [ Bytecode ] ──> Nível 0: Interpretador Puro (Início imediato sem pausas)
                       │
                       │ Contadores de Invocação e Laço disparam limiares
                       ▼
                  Níveis 1 a 3: Compilador C1 (Client Compiler)
                  • Compilação nativa rápida
                  • Otimizações locais básicas
                  • Instrumentação de telemetria e coleta de perfis em tempo real
                       │
                       │ Identificação de "Hotspot" crítico sob alta carga
                       ▼
                  Nível 4: Compilador C2 (Server Compiler / Opto)
                  • Inlining Agressivo de Métodos
                  • Alocação Global de Registradores
                  • Desenrolamento de Laço (Loop Unrolling)
                  • Otimizações Especulativas Guiadas por Perfil (PGO)
```

1. **Fase de Interpretação e Perfilamento:** Ao ser invocado pela primeira vez, o método `calcularFibonacci` é executado pelo interpretador de bytecode para evitar latência inicial de compilação. Concomitantemente, contadores de invocação de método e contadores de ramificação de laço (*backedge counters*) monitoram a frequência de repetição.
2. **Compilação C1 (Níveis 1 a 3):** Quando os contadores ultrapassam os primeiros limiares, o compilador C1 compila o método para código nativo com otimizações simples, inserindo sondas de instrumentação para coletar dados sobre o fluxo de execução real.
3. **Compilação C2 (Nível 4 - Server Compiler):** Como o laço executou milhões de iterações consecutivas, a JVM identificou o método como um ponto crítico supremo (*Hotspot*). O compilador C2 foi acionado em segundo plano e aplicou otimizações agressivas:
   - **Inlining de Método:** O corpo de `calcularFibonacci` foi incorporado diretamente no ponto de chamada, eliminando o overhead de criação de frames de pilha na memória.
   - **Desenrolamento de Laço (*Loop Unrolling*):** As 39 iterações do laço foram parcialmente desenroladas, diminuindo o número de instruções de salto condicional e melhorando o uso do pipeline de instruções do processador.
   - **Alocação de Registradores:** As variáveis iterativas `a`, `b` e `c` foram alocadas permanentemente em registradores de alta velocidade da CPU (como `RAX`, `RBX`, `RCX`), eliminando acessos redundantes à memória RAM ou à pilha.
   - **Otimização Guiada por Perfil Real (*Profile-Guided Optimization - PGO*):** Ao contrário de um compilador AOT estático, que deve gerar código defensivo e genérico prevendo qualquer entrada que o usuário venha a passar, o compilador JIT sabe exatamente qual é o perfil real de tráfego do programa em tempo de execução.

---

## 2.5 Conexão com Cenários Reais e Critérios Arquiteturais de Escolha

Os resultados experimentais comprovam que não existe um paradigma universalmente superior; cada um atende a requisitos arquiteturais distintos na indústria de software:

| Cenário Tecnológico | Paradigma Recomendado | Racional Técnico e Justificativa de Engenharia |
|---|---|---|
| **Ferramentas de Linha de Comando (CLIs)** (ex: `git`, `docker`, `curl`, `ripgrep`) | **Compilação AOT** (C, Rust, Go) | O usuário espera que o comando responda em frações de segundo e o processo se encerra logo em seguida. Uma penalidade de inicialização de 40 ms da JVM tornaria a ferramenta lenta e desagradável. |
| **Funções Serverless / FaaS** (ex: AWS Lambda, Google Cloud Functions) | **Compilação AOT** (C, Rust, Go, GraalVM Native Image) | As funções serverless são instanciadas sob demanda a cada requisição. O custo de *Cold Start* da JVM impacta diretamente o tempo de resposta do cliente e eleva os custos de faturamento em nuvem. |
| **Sistemas Embarcados e IoT** (ex: microcontroladores automotivos, dispositivos médicos) | **Compilação AOT** (C, C++, Rust) | Memória RAM extremamente escassa (medida em KB ou poucos MB), sem espaço físico para carregar uma máquina virtual de dezenas de megabytes. Além disso, a latência imprevisível das pausas do JIT e do Garbage Collector é inaceitável em sistemas de tempo real estrito (*Hard Real-Time*). |
| **Microsserviços de Backend e APIs Corporativas** (ex: Spring Boot, Quarkus JIT, ASP.NET Core) | **Compilação JIT** (Java JVM, C# .NET) | Os servidores permanecem em execução contínua por semanas ou meses. O custo de inicialização de alguns segundos na inicialização é insignificante frente a dias de operação estável, e as otimizações dinâmicas do JIT maximizam o throughput sob carga real de tráfego. |
| **Processamento de Big Data em Larga Escala** (ex: Apache Spark, Kafka, Apache Flink) | **Compilação JIT** (Java, Scala) | Processos de processamento massivo de fluxos de dados beneficiam-se enormemente da capacidade do compilador JIT de identificar padrões repetitivos e otimizar pipelines analíticos em tempo de execução. |

---

# 3. Conclusão Geral do Laboratório

A realização deste laboratório conectou de forma sólida as bases teóricas da ciência da computação com as realidades práticas da engenharia de software de alto desempenho:

1. **Na Atividade 1 (Mini-Compilador):** Compreendi na prática como uma linguagem de programação funciona por baixo dos panos. Regras gramaticais formais (CFG) e algoritmos preditivos de parsing transformam caracteres planos em estruturas hierárquicas ricas (AST). Ficou evidente que o desacoplamento em fases (Lexer, Parser, IR e Avaliador) é indispensável para garantir manutenibilidade, testabilidade e portabilidade em qualquer arquitetura de software.
2. **Na Atividade 2 (Microbenchmark JIT vs. AOT):** Desmistifiquei os mitos de desempenho computacional. O microbenchmark experimental comprovou que a compilação AOT reina absoluta na velocidade de inicialização imediata e economia de memória, enquanto o modelo JIT, apesar do custo inicial de bootstrap da máquina virtual, demonstra notável capacidade de adaptação dinâmica e aumento contínuo de throughput graças aos compiladores de otimização em camadas (HotSpot C2).

---

# 4. Estrutura de Arquivos e Reprodutibilidade

Todos os arquivos desenvolvidos para este laboratório estão disponíveis na pasta [`laboratorios/lab4`](.):

- [`relatorio.md`](relatorio.md): Este relatório técnico detalhado e fundamentado.
- [`README.md`](README.md): Instruções passo a passo para compilação e execução dos testes.
- **Artefatos da Atividade 1 (Mini-Compilador):**
  - [`atividade1/mini_compiler.py`](atividade1/mini_compiler.py): Código-fonte completo do Lexer, Parser, AST e exportador JSON.
  - [`atividade1/test_mini_compiler.py`](atividade1/test_mini_compiler.py): Suíte de testes automatizados com 7 casos de teste.
  - [`atividade1/evidencias/print-terminal-mini-compiler.png`](atividade1/evidencias/print-terminal-mini-compiler.png): Print real de terminal da execução com a expressão `2+3*5`.
  - [`atividade1/evidencias/print-terminal-testes.png`](atividade1/evidencias/print-terminal-testes.png): Print real de terminal da execução dos testes unitários.
  - [`atividade1/evidencias/saida-execucao.txt`](atividade1/evidencias/saida-execucao.txt): Saída textual bruta salva.
  - [`atividade1/evidencias/ast-representacao.json`](atividade1/evidencias/ast-representacao.json): Representação intermediária em JSON exportada.
- **Artefatos da Atividade 2 (Microbenchmark):**
  - [`atividade2/fibonacci.c`](atividade2/fibonacci.c): Código em C para compilação estática nativa AOT.
  - [`atividade2/Fibonacci.java`](atividade2/Fibonacci.java): Código em Java para execução na JVM com compilador JIT.
  - [`atividade2/benchmark.py`](atividade2/benchmark.py): Script de automação e medição estatística do benchmark.
  - [`atividade2/evidencias/print-terminal-fibonacci-c.png`](atividade2/evidencias/print-terminal-fibonacci-c.png): Print real de terminal da medição AOT em C via `time`.
  - [`atividade2/evidencias/print-terminal-fibonacci-java.png`](atividade2/evidencias/print-terminal-fibonacci-java.png): Print real de terminal da medição JIT em Java via `time`.
  - [`atividade2/evidencias/print-terminal-benchmark.png`](atividade2/evidencias/print-terminal-benchmark.png): Print real de terminal do benchmark sob carga contínua.
  - [`atividade2/evidencias/saida-c.txt`](atividade2/evidencias/saida-c.txt): Tempos brutos observados na execução de C.
  - [`atividade2/evidencias/saida-java.txt`](atividade2/evidencias/saida-java.txt): Tempos brutos observados na execução de Java.
  - [`atividade2/evidencias/benchmark_resultados.txt`](atividade2/evidencias/benchmark_resultados.txt): Relatório comparativo com todas as rodadas de testes.
