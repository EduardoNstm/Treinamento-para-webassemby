# Laboratórios de Linguagens de Programação e WebAssembly

Este repositório reúne exercícios da disciplina de Linguagens de Programação da Jala University. O material serve para estudo e prática, com laboratórios e tarefas que incluem código-fonte, testes, relatórios e evidências de execução. Os laboratórios vão de paradigmas de programação à compilação de C para WebAssembly e ao empacotamento de aplicações JavaScript.

## Laboratórios

| Laboratório | Conteúdo |
| --- | --- |
| [Lab 2](laboratorios/lab2/) | Notebooks sobre programação estruturada em C, orientação a objetos em Java e estilos funcional e imperativo em Python. |
| [Lab 3](laboratorios/lab3/README.md) | Contagem de palavras em Python e JavaScript e comparação entre abordagens funcional e orientada a objetos. |
| [Lab 4](laboratorios/lab4/README.md) | Minicompilador de expressões aritméticas em Python e microbenchmark de compilação AOT em C e JIT em Java. |
| [Lab 5](laboratorios/lab5/README.md) | Interpretador de expressões aritméticas e transpiler de ToyLang para JavaScript. |
| [Lab 6](laboratorios/lab6/README.md) | Aplicação web que calcula métricas numéricas com um módulo em C compilado para WebAssembly. |
| [Lab 7](laboratorios/lab7/README.md) | Criação de um pacote npm e empacotamento e minificação de JavaScript com esbuild. |
| [Capstone intermediário](laboratorios/Capstone%20Mid%20Term/README.md) | Tradutor de uma minilinguagem imperativa para assembly x86-64, com testes unitários e de integração. |

## Tarefas

| Tarefa | Conteúdo |
| --- | --- |
| [Tarefa 2](tarefas/tarefa2/README.md) | Polimorfismo aplicado ao envio de notificações em Python. |
| [Tarefa 3](tarefas/tarefa3/README.md) | Cadastro de consumidores em Python nos estilos estruturado e orientado a objetos. |
| [Tarefa 4](tarefas/tarefa4/README.md) | Otimização de programas C com LLVM e Clang e análise do código gerado. |
| [Tarefa 5](tarefas/tarefa5/README.md) | Calculadora JavaScript e comparação dos resultados antes e depois da transpilação com Babel. |
| [Tarefa 6](tarefas/tarefa6/README.md) | Processamento numérico no navegador com C++, WebAssembly e testes. |
| [Tarefa 7](tarefas/tarefa7/README.md) | Relatório e diagramas sobre CI/CD, ferramentas de build e DevSecOps. |

## Executar o exemplo de WebAssembly

A partir da raiz do repositório, inicie um servidor local com Python 3.

```bash
python3 -m http.server 8000 --bind 127.0.0.1 --directory laboratorios/lab6
```

Abra `http://127.0.0.1:8000/` no navegador e preencha o formulário com uma lista de inteiros e um limite. A página calcula a média, o máximo, o mínimo, a amplitude e a quantidade de valores acima do limite. O laboratório já inclui o módulo `.wasm`. Consulte o README do Lab 6 para recompilá-lo com Emscripten.
