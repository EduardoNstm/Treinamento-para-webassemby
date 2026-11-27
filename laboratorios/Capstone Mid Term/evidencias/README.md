# Execution Evidence

This folder contains five terminal captures from running the project on Linux x86-64:

1. **`01-traducao-execucao.png`** — reads [`exemplos/programa.mini`](../exemplos/programa.mini), translates it to GNU Assembler (`build/programa.s`), compiles and links it with the C harness using GCC (`-Wall -Wextra -Werror`), then runs `./build/programa`, which returns `0`.
2. **`02-testes-unitarios.png`** — runs the unit suite (`PYTHONPATH=src python3 -m unittest discover -s tests/unit -v`); all 22 tests pass.
3. **`03-testes-integracao.png`** — runs the integration suite (`PYTHONPATH=src python3 -m unittest discover -s tests/integration -v`); all 3 end-to-end tests pass.
4. **`04-assembly-gerado.png`** — shows the complete numbered output of `nl -ba build/programa.s`, the GNU Assembler code generated for the assignment program.
5. **`05-validacao-erros-e-precedencia.png`** — demonstrates CLI rejection of lexical, syntax, and semantic errors (exit status `1`), followed by compilation and execution of a precedence example (`2 + 3 * 4`, returning `14`).
