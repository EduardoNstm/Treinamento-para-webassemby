# Laboratório 4 — Mini-Compilador e Microbenchmark JIT vs. AOT

Este laboratório reúne as duas atividades práticas da unidade: a implementação das fases essenciais de um mini-compilador de expressões aritméticas em Python e a condução de um microbenchmark experimental comparando as abordagens de compilação Ahead-Of-Time (C com GCC) e Just-In-Time (Java na JVM com HotSpot).

---

## Repositório e Código-Fonte

Os arquivos desenvolvidos para este laboratório estão localizados na pasta `laboratorios/lab4`:

- **Atividade 1 — Mini-Compilador:**
  - Código-fonte principal: [`atividade1/mini_compiler.py`](atividade1/mini_compiler.py)
  - Suíte de testes unitários: [`atividade1/test_mini_compiler.py`](atividade1/test_mini_compiler.py)
  - Evidências e saídas salvas: [`atividade1/evidencias/`](atividade1/evidencias/)
- **Atividade 2 — Microbenchmark JIT vs. AOT:**
  - Código-fonte C (AOT): [`atividade2/fibonacci.c`](atividade2/fibonacci.c)
  - Código-fonte Java (JIT): [`atividade2/Fibonacci.java`](atividade2/Fibonacci.java)
  - Automação e medição estatística: [`atividade2/benchmark.py`](atividade2/benchmark.py)
  - Evidências e relatórios salvos: [`atividade2/evidencias/`](atividade2/evidencias/)

---

## Requisitos do Ambiente

- **Python:** Versão 3.10 ou superior (testado no Python 3.13.5).
- **GCC:** Compilador C nativo com suporte a C99 ou superior (testado com GCC 14.2.0).
- **Java:** OpenJDK 21 ou superior com suporte a compilação HotSpot (testado no OpenJDK 21.0.13).
- Não são necessárias dependências externas ou bibliotecas de terceiros (apenas bibliotecas padrão das linguagens).

---

## Estrutura de Arquivos

```text
lab4/
├── relatorio.md                     # Relatório técnico completo de desenvolvimento e análise
├── README.md                        # Guia de execução e reprodução do laboratório
├── atividade1/
│   ├── mini_compiler.py             # Implementação do Lexer, Parser, AST e exportador JSON
│   ├── test_mini_compiler.py        # Testes automatizados (7 casos de teste)
│   └── evidencias/
│       ├── saida-execucao.txt       # Saída em texto puro da execução da expressão 2+3*5
│       ├── print-terminal-mini-compiler.png # Print de terminal da execução do compilador
│       ├── print-terminal-testes.png        # Print de terminal da suíte de testes
│       └── ast-representacao.json   # Árvore exportada em formato JSON padronizado
└── atividade2/
    ├── fibonacci.c                  # Algoritmo de Fibonacci iterativo em C
    ├── Fibonacci.java               # Algoritmo de Fibonacci iterativo em Java
    ├── benchmark.py                 # Script orquestrador de compilação e medições
    └── evidencias/
        ├── saida-c.txt              # Tempos observados na compilação AOT (C)
        ├── print-terminal-fibonacci-c.png    # Print de terminal da execução em C (time)
        ├── saida-java.txt           # Tempos observados na execução JIT (Java)
        ├── print-terminal-fibonacci-java.png # Print de terminal da execução em Java (time)
        ├── benchmark_resultados.txt # Tabela de dados brutos das duas dimensões de teste
        └── print-terminal-benchmark.png      # Print de terminal do benchmark sob carga
```

---

## Como Executar

### 1. Atividade 1 — Mini-Compilador

Para executar o mini-compilador com a expressão padrão (`2+3*5`), execute a partir da raiz do laboratório:

```bash
python3 atividade1/mini_compiler.py
```

Para passar uma expressão aritmética personalizada (com suporte a números inteiros, adição `+` e multiplicação `*`):

```bash
python3 atividade1/mini_compiler.py "10 + 4 * 2"
```

Para rodar a suíte de testes unitários:

```bash
python3 atividade1/test_mini_compiler.py
```

### 2. Atividade 2 — Microbenchmark JIT vs. AOT

Para compilar os programas manualmente:

```bash
# Compilar versão AOT em C com otimizações (-O2)
gcc -O2 atividade2/fibonacci.c -o atividade2/fibonacci

# Compilar versão Java para bytecode
javac atividade2/Fibonacci.java
```

Para executar as versões padrão e verificar o valor calculado:

```bash
# Execução AOT
./atividade2/fibonacci

# Execução JIT
java -cp atividade2 Fibonacci
```

Para rodar a bateria completa de microbenchmark (com 5 rodadas de inicialização via `time` e 5 lotes sob carga contínua com 5 milhões de repetições por lote):

```bash
python3 atividade2/benchmark.py
```

---

## Resumo dos Resultados Obtidos

1. **Atividade 1:** A cadeia `2+3*5` gerou os tokens `[NUM(2), PLUS, NUM(3), MUL, NUM(5)]`. O parser garantiu a precedência correta gerando a árvore com raiz `+` e nó direito `3 * 5`, resultando semanticamente em `17`.
2. **Atividade 2:**
   - **Inicialização do Processo (Startup via time):** C (AOT) iniciou em **1,10 ms** em média, contra **41,79 ms** do Java (JIT), confirmando a inicialização ~38x mais rápida do binário nativo.
   - **Execução Sob Carga (Throughput e Warmup):** Sob regime contínuo, a JVM acionou o compilador JIT C2 (Tier 4), reduzindo o tempo do lote de **47,24 ms** para **24,24 ms** (ganho de 48,7%), superando a execução equivalente em C.

