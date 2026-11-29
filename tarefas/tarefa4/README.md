# Tarefa 4 — Otimização de Código C com LLVM / Clang / Godbolt

Este repositório contém a implementação e análise experimental da **Tarefa 4** da disciplina de **Linguagens de Programação** (Jala University).

- **Autor:** Eduardo Nascimento do Monte
- **Ambiente:** Linux Debian x86_64, Compilador Clang versão 19.1.7 (LLVM 19.1.7)

---

## 📁 Estrutura de Arquivos

```text
tarefas/tarefa4/
├── .gitignore                      # Ignora os binários executáveis gerados
├── README.md                       # Guia de instruções e reprodutibilidade
├── relatorio.md                    # Relatório técnico completo com tabelas e análises
├── programa1_aritmetica.c          # Código em C com redundâncias de expressões e subexpressões
├── programa2_loop.c                # Código em C com laço de repetição (1.000.000 iterações) e redundâncias
└── evidencias/
    ├── print-terminal-compilacao.png        # Print real do terminal com comandos de compilação
    ├── print-terminal-size.png              # Print real com inspeção de tamanho (size e ls -lh)
    ├── print-terminal-execucao.png          # Print real com execução de todos os binários
    ├── print-terminal-analise-assembly.png  # Print comparando assembly de -O0 vs -O2
    ├── programa1_O0.ll                      # Representação intermediária LLVM IR (O0)
    ├── programa1_O2.ll                      # Representação intermediária LLVM IR (O2)
    ├── programa1_O3.ll                      # Representação intermediária LLVM IR (O3)
    ├── programa2_O0.ll                      # Representação intermediária LLVM IR (O0)
    ├── programa2_O2.ll                      # Representação intermediária LLVM IR (O2)
    ├── programa2_O3.ll                      # Representação intermediária LLVM IR (O3)
    ├── programa1_O0.s                       # Assembly x86-64 do Programa 1 (O0)
    ├── programa1_O2.s                       # Assembly x86-64 do Programa 1 (O2)
    ├── programa1_Os.s                       # Assembly x86-64 do Programa 1 (Os)
    ├── programa1_Oz.s                       # Assembly x86-64 do Programa 1 (Oz)
    ├── programa2_O0.s                       # Assembly x86-64 do Programa 2 (O0)
    ├── programa2_O2.s                       # Assembly x86-64 do Programa 2 (O2)
    ├── programa2_Os.s                       # Assembly x86-64 do Programa 2 (Os)
    ├── programa2_Oz.s                       # Assembly x86-64 do Programa 2 (Oz)
    ├── saida-compilacao.txt                 # Log textual dos comandos de compilação
    ├── saida-size.txt                       # Log textual da saída do utilitário size
    └── saida-execucao.txt                   # Log textual dos testes de execução
```

---

## 🚀 Como Reproduzir o Experimento

### 1. Compilação com Todos os Níveis de Otimização

Para compilar o **Programa 1** (Aritmética):
```bash
clang programa1_aritmetica.c -O0 -o programa1_O0
clang programa1_aritmetica.c -O1 -o programa1_O1
clang programa1_aritmetica.c -O2 -o programa1_O2
clang programa1_aritmetica.c -O3 -o programa1_O3
clang programa1_aritmetica.c -Os -o programa1_Os
clang programa1_aritmetica.c -Oz -o programa1_Oz
```

Para compilar o **Programa 2** (Laço de Repetição):
```bash
clang programa2_loop.c -O0 -o programa2_O0
clang programa2_loop.c -O1 -o programa2_O1
clang programa2_loop.c -O2 -o programa2_O2
clang programa2_loop.c -O3 -o programa2_O3
clang programa2_loop.c -Os -o programa2_Os
clang programa2_loop.c -Oz -o programa2_Oz
```

---

### 2. Geração da Representação Intermediária LLVM IR (`.ll`)

```bash
clang -S -emit-llvm programa1_aritmetica.c -O0 -o evidencias/programa1_O0.ll
clang -S -emit-llvm programa1_aritmetica.c -O2 -o evidencias/programa1_O2.ll
clang -S -emit-llvm programa1_aritmetica.c -O3 -o evidencias/programa1_O3.ll

clang -S -emit-llvm programa2_loop.c -O0 -o evidencias/programa2_O0.ll
clang -S -emit-llvm programa2_loop.c -O2 -o evidencias/programa2_O2.ll
clang -S -emit-llvm programa2_loop.c -O3 -o evidencias/programa2_O3.ll
```

---

### 3. Geração do Código de Montagem Assembly x86-64 (`.s`)

```bash
clang -S programa1_aritmetica.c -O0 -o evidencias/programa1_O0.s
clang -S programa1_aritmetica.c -O2 -o evidencias/programa1_O2.s
clang -S programa2_loop.c -O0 -o evidencias/programa2_O0.s
clang -S programa2_loop.c -O2 -o evidencias/programa2_O2.s
```

---

### 4. Comparação dos Tamanhos dos Binários

```bash
size programa1_O0 programa1_O1 programa1_O2 programa1_O3 programa1_Os programa1_Oz
size programa2_O0 programa2_O1 programa2_O2 programa2_O3 programa2_Os programa2_Oz
ls -lh programa1_O* programa2_O*
```

---

### 5. Execução e Verificação de Saída

```bash
./programa1_O0
./programa1_O2
./programa2_O0
./programa2_O2
```

Saídas esperadas:
- Programa 1: `Resultado: 24`
- Programa 2: `Suma: 1783293664`

Para a análise aprofundada dos resultados, consulte o documento [`relatorio.md`](relatorio.md).
