# JALA UNIVERSITY

## SOFTWARE ENGINEERING

### LINGUAGEM DE PROGRAMAÇÃO

**EDUARDO NASCIMENTO DO MONTE**

**LABORATÓRIO 3**


---

## SUMÁRIO

1. [Atividade #1 — Workshop de Linguagem de Scripting](#atividade-1--workshop-de-linguagem-de-scripting)
2. [Atividade #2 — Oficina de Linguagem Multiparadigma](#atividade-2--oficina-de-linguagem-multiparadigma)

---

# Atividade #1 — Workshop de Linguagem de Scripting

## 1. Objetivo e metodologia

O objetivo foi automatizar a leitura e a análise de um texto com várias linhas, identificando as cinco palavras mais frequentes. A mesma tarefa foi implementada em Python e JavaScript para observar a sintaxe, os recursos disponíveis e a organização do fluxo em cada linguagem.

As duas versões usam o mesmo arquivo de entrada, [`atividade1/texto.txt`](atividade1/texto.txt), composto por três frases em português. O processamento segue as etapas de leitura em UTF-8, normalização das palavras, contagem das ocorrências, ordenação e impressão do resultado. Palavras são comparadas sem distinção entre maiúsculas e minúsculas; pontuação e números são ignorados. Quando há empate de frequência, as palavras são ordenadas alfabeticamente para manter a saída determinística.

## 2. Implementações

| Linguagem e estilo | Arquivo | Característica técnica |
|---|---|---|
| Python — scripting | `atividade1/contar_palavras.py` | `Path` para leitura, expressão regular para tokenização e `Counter` para acumular frequências. |
| JavaScript — scripting | `atividade1/contar_palavras.js` | `fs` e `path` para leitura, expressão regular Unicode e `Map` para acumular frequências. |

Nas duas versões, a função principal coordena a leitura e a apresentação; a lógica de contagem foi separada em uma função própria. O caminho do arquivo é derivado da localização do script, assim a execução não depende da pasta atual do terminal. Erros de leitura e arquivos sem palavras recebem tratamento explícito.

## 3. Resultado da execução

As duas implementações foram executadas com o mesmo arquivo e produziram os mesmos resultados:

| Palavra | Frequência |
|---|---:|
| a | 2 |
| automatizar | 2 |
| com | 2 |
| dia | 2 |
| e | 2 |

**Python**

![Saída da execução da versão Python](atividade1/evidencias/saida-python.svg)

**JavaScript**

![Saída da execução da versão JavaScript](atividade1/evidencias/saida-javascript.svg)

## 4. Tabela comparativa

| Critério | Python — scripting | JavaScript — scripting |
|---|---|---|
| Sintaxe | Funções, `Path`, expressão regular e `Counter` | Funções, `fs`, expressão regular e `Map` |
| Organização | Leitura e apresentação em `main()`; contagem isolada em função | Leitura e apresentação em `main()`; contagem isolada em função |
| Linhas não vazias | 27 | 41 |
| Legibilidade | Direta; `Counter` expressa a contagem de forma concisa | Explícita; o `Map` e o laço mostram como cada ocorrência é acumulada |
| Facilidade de depuração | A função de contagem pode ser inspecionada separadamente da leitura e da impressão | O conteúdo do mapa pode ser conferido após cada palavra e antes da ordenação |
| Vantagem principal | Menos código para acumular e ordenar ocorrências com recursos da biblioteca padrão | Integração direta com APIs do Node.js e tratamento explícito do mapa de frequências |
| Limitação principal | A expressão regular pode exigir atenção para regras de tokenização específicas | A solução tem mais linhas e mais etapas explícitas para construir e ordenar as frequências |

Contagem: linhas físicas não vazias, incluindo comentários. A diferença de tamanho não representa, por si só, diferença de desempenho ou qualidade; parte dela decorre das APIs e das escolhas idiomáticas de cada linguagem.

## 5. Comparação com a Semana 2 e eficiência

No Laboratório 2, as soluções da primeira atividade contabilizaram 38 linhas não vazias em C estruturado, 44 em Java orientado a objetos e 24 em Python funcional. A tarefa anterior era diferente, portanto esses números servem como referência de tamanho e não como uma comparação direta de implementações equivalentes. Neste exercício, a versão Python ficou com 27 linhas e a versão JavaScript com 41.

O que mudou de forma mais clara foi a quantidade de estrutura necessária para chegar a uma automação executável. A tarefa pode ser resolvida em uma sequência curta de leitura, transformação e saída, sem criar classes para representar o arquivo ou o relatório. Comparada ao estilo orientado a objetos, essa forma evita código de construção de objetos que não acrescentaria comportamento necessário neste caso. O estilo funcional também pode separar transformações em funções, mas não é obrigatório compor um pipeline para resolver este fluxo simples.

O scripting trouxe três vantagens para a atividade: rapidez para implementar uma tarefa repetitiva, execução direta pelo interpretador e uso de bibliotecas prontas para operações comuns. A separação da contagem em uma função também deixa a depuração localizada: é possível conferir o texto, as palavras identificadas e o mapa de frequências em pontos distintos.

Considerando `N` palavras no arquivo e `V` palavras distintas, a leitura e a contagem percorrem o texto em tempo linear, O(N). A ordenação completa das palavras distintas custa O(V log V), e o mapa de frequências ocupa O(V) de memória. Este exercício não mediu tempo de execução; a quantidade de linhas não permite concluir qual linguagem é mais rápida.

## 6. Reflexão final

Para esta automação, o estilo de scripting foi adequado porque o problema tem uma entrada simples e um resultado objetivo. A solução Python ficou mais concisa devido ao `Counter`; a versão JavaScript deixou mais etapas da contagem visíveis e usou os recursos do Node.js para trabalhar com o arquivo. Em ambos os casos, foi fácil localizar a lógica principal e repetir a execução.

O exercício também mostrou que a simplicidade do scripting funciona melhor enquanto o escopo permanece pequeno e bem definido. Se o programa passasse a processar vários formatos de arquivo ou gerar diferentes tipos de relatório, seria importante ampliar a separação de responsabilidades, seja com funções, módulos ou classes.

# Atividade #2 — Oficina de Linguagem Multiparadigma

## 1. Objetivo e entradas

O objetivo foi gerenciar uma lista de números inteiros, obter os números pares e calcular a média. Implementei o problema em Python de duas formas, usando os mesmos dados de entrada em ambas: `[2, 5, 8, 11, 14]`.

O resultado esperado era a lista de pares `[2, 8, 14]` e a média `8.0`. As duas versões apresentam a lista original e os resultados no console.

## 2. Implementações e processamento passo a passo

| Abordagem | Arquivo | Característica técnica |
|---|---|---|
| Orientada a objetos | `atividade2/oop.py` | Classe `ListaNumeros`, atributo para a lista e métodos `obter_pares()` e `calcular_media()`. |
| Funcional | `atividade2/funcional.py` | `filter()` para selecionar os pares e `reduce()` para somar os valores antes do cálculo da média. |

Na versão orientada a objetos, o construtor recebe a lista e a armazena no atributo `numeros`. `obter_pares()` percorre os valores e seleciona os divisíveis por dois. `calcular_media()` soma os elementos e divide o total pela quantidade de itens.

Na versão funcional, `filter()` produz os pares a partir da lista original. A função de média verifica se há elementos e, em caso afirmativo, usa `reduce()` para acumular a soma; depois divide o resultado pelo tamanho da lista. Em ambas as implementações, uma lista vazia retorna `None` para a média, evitando divisão por zero.

## 3. Resultado verificado

As duas implementações apresentaram os mesmos resultados:

```text
Lista: [2, 5, 8, 11, 14]
Números pares: [2, 8, 14]
Média: 8.0
```

**Versão orientada a objetos**

![Saída da execução orientada a objetos](atividade2/evidencias/saida-oop.svg)

**Versão funcional**

![Saída da execução funcional](atividade2/evidencias/saida-funcional.svg)

## 4. Comparação dos estilos

| Critério | Orientado a objetos | Funcional |
|---|---|---|
| Sintaxe | Classe, atributo, construtor e métodos | Funções, `filter()`, `reduce()` e `lambda` |
| Dados | Lista armazenada na instância `ListaNumeros` | Lista recebida e processada por funções |
| Linhas não vazias | 21 | 17 |
| Organização | Dados e operações relacionadas ficam reunidos no objeto | As etapas de seleção e soma aparecem como transformações dos dados |
| Legibilidade | Métodos nomeados tornam a responsabilidade de cada operação clara | Fluxo conciso para quem já conhece funções de ordem superior |
| Vantagem | Facilita associar novas regras e operações à entidade que representa a lista | Evita estado de objeto e deixa o processamento pontual compacto |
| Limitação | Acrescenta uma classe para um problema com apenas duas operações | `lambda` e `reduce()` podem ser menos familiares e menos simples de depurar para iniciantes |

Contagem: linhas físicas não vazias, incluindo comentários. A contagem considera as versões entregues neste laboratório.

## 5. Eficiência e cuidados

As duas versões percorrem a lista para selecionar os pares e para calcular a média. Para `n` valores, o custo temporal é O(n). A lista de pares ocupa espaço proporcional à quantidade de pares encontrados, O(p), em que `p ≤ n`. O cálculo da média usa uma soma e a quantidade de elementos; a implementação funcional realiza a soma com `reduce()`.

Não foram feitos benchmarks, pois o objetivo foi comparar a organização do código, e não o desempenho dos estilos. Para a lista pequena do exercício, a diferença prática de execução não é relevante. A contagem de linhas também não deve ser interpretada como medida de eficiência em tempo de execução.

## 6. Reflexão final

Para este problema, a versão funcional pareceu mais rápida de escrever e ler como uma sequência de operações sobre a lista. A versão orientada a objetos foi um pouco maior, mas deixa um lugar claro para reunir novos comportamentos caso a lista passe a ter outras regras. A principal diferença observada está na forma de organizar a lógica, e não no resultado: as duas abordagens produziram os mesmos pares e a mesma média.

Concluo que Python permite escolher o estilo de acordo com a necessidade do problema. Para uma transformação pontual, funções como `filter()` e `reduce()` são suficientes. Quando os dados precisam carregar comportamentos relacionados, a classe pode oferecer uma organização mais adequada. Neste exercício, os dois paradigmas foram válidos, com vantagens e limitações diferentes.
