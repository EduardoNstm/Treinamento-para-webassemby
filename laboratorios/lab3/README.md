# Laboratório 3 — Scripting e multiparadigma

Este laboratório reúne as Atividades 1 e 2 do workshop. As soluções usam Python e JavaScript para contar palavras e Python para mostrar duas formas de resolver o exercício de pares e média.

## Repositório e código-fonte

O repositório do projeto está no [GitLab](https://gitlab.com/Eduardo.Nstm/linguagem-de-programacao#). Os códigos-fonte deste laboratório estão na pasta `laboratorios/lab3`:

- **Atividade 1 — Scripting:** `atividade1/contar_palavras.py` e `atividade1/contar_palavras.js`.
- **Atividade 2 — Multiparadigma:** `atividade2/oop.py` e `atividade2/funcional.py`.

O arquivo de entrada da primeira atividade está em `atividade1/texto.txt`.

## Requisitos

- Python 3.10 ou superior (as anotações de tipo usam `list[int]`).
- Node.js 18 ou superior para executar a versão JavaScript.
- Não são necessárias bibliotecas externas.

## Estrutura

- `plano-implementacao.md`: etapas e critérios de aceitação.
- `relatorio.md`: desenvolvimento, resultados e comparação das abordagens.
- `atividade1/texto.txt`: texto analisado pelos scripts.
- `atividade1/contar_palavras.py` e `atividade1/contar_palavras.js`: versões de scripting.
- `atividade2/oop.py` e `atividade2/funcional.py`: versões orientada a objetos e funcional.
- `*/evidencias/`: saídas de console salvas durante a execução.
- `gerar_evidencias.py`: cria versões SVG legíveis dessas saídas, sem dependências externas.

## Como executar

Na raiz do projeto, execute:

```bash
python3 laboratorios/lab3/atividade1/contar_palavras.py
node laboratorios/lab3/atividade1/contar_palavras.js
python3 laboratorios/lab3/atividade2/oop.py
python3 laboratorios/lab3/atividade2/funcional.py
```

Os scripts da Atividade 1 sempre leem o arquivo `texto.txt` ao lado do próprio código. A ordenação mostra as palavras mais frequentes primeiro; em caso de empate, usa ordem alfabética. Se quiser testar outro texto, substitua o conteúdo desse arquivo.

## Resultados esperados

As duas versões da Atividade 1 devem listar `a`, `automatizar`, `com`, `dia` e `e`, cada uma com frequência 2, para o texto fornecido. Nas duas versões da Atividade 2, a lista é `[2, 5, 8, 11, 14]`, os pares são `[2, 8, 14]` e a média é `8.0`.

## Evidências

Os arquivos `.txt` guardam a saída padrão observada; os `.svg` são visualizações dessas mesmas saídas. Para recriar as imagens após uma nova execução, rode `python3 laboratorios/lab3/gerar_evidencias.py`. Elas são registros visuais do console, não fotografias da tela do computador.
