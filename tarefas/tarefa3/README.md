# Tarefa 3 — Registro de Consumidores e Comparação de Paradigmas

O relatório técnico completo está em [`relatorio.md`](relatorio.md).  
As evidências visuais (prints de terminal em formato PNG) estão na pasta [`evidencias/`](evidencias/).

---

## Implementações

A atividade foi desenvolvida em **Python** abordando o mesmo problema de registro e consulta de consumidores sob duas perspectivas:

1. **Abordagem Estruturada:** [`consumidores_estruturado.py`](consumidores_estruturado.py)  
   Utiliza estruturas simples de dados (dicionários e listas) manipuladas diretamente por funções e procedimentos (`criar_consumidor`, `registrar_consumidor`, `buscar_consumidores_por_cidade`).
2. **Abordagem Orientada a Objetos:** [`consumidores_oo.py`](consumidores_oo.py)  
   Encapsula os dados e comportamentos nas classes `Consumidor` (entidade) e `CadastroConsumidores` (repositório e operações de negócio).

---

## Como Executar

A partir da raiz do repositório:

```bash
# Executar a solução estruturada
python3 tarefas/tarefa3/consumidores_estruturado.py

# Executar a solução orientada a objetos
python3 tarefas/tarefa3/consumidores_oo.py
```

---

## Resumo das Respostas às Perguntas do Enunciado

1. **Onde os dados são armazenados em cada solução?**  
   - *Estruturada:* em dicionários passivos agrupados em uma lista padrão em memória (`banco_consumidores = []`), acessíveis diretamente por qualquer função.
   - *Orientada a Objetos:* como atributos de instância encapsulados nos objetos da classe `Consumidor` (`self._nome`, `self._cidade`, etc.) e gerenciados internamente por `CadastroConsumidores`.

2. **Onde o comportamento do programa é definido em cada solução?**  
   - *Estruturada:* em funções procedurais autônomas desacopladas dos dados, recebendo a lista como parâmetro.
   - *Orientada a Objetos:* em métodos pertencentes às próprias classes (`Consumidor.reside_em`, `CadastroConsumidores.buscar_por_cidade`), unindo dados e comportamento.

3. **Qual solução se mostra mais fácil de estender caso posteriormente seja adicionado o atributo email?**  
   - A **Orientada a Objetos**, pois a alteração fica concentrada exclusivamente no construtor e propriedades de `Consumidor`, sem quebrar métodos externos. Na estruturada, a mudança afeta todas as funções que constroem e formatam o dicionário.

4. **Qual solução se mostra mais clara se o sistema crescer e forem adicionadas mais operações?**  
   - A **Orientada a Objetos**, pois permite distribuir responsabilidades em classes coesas, aplicar polimorfismo e validações sem poluir o escopo global com dezenas de funções soltas manipulando listas.

5. **Quais vantagens e desvantagens você observou em cada paradigma?**  
   - *Estruturada:* vantagem de rapidez e menos código inicial para scripts curtos; desvantagem de alto acoplamento, ausência de encapsulamento e baixa escalabilidade.
   - *Orientada a Objetos:* vantagem de forte encapsulamento, manutenibilidade, segurança e reutilização; desvantagem de maior verbosidade inicial para tarefas extremamente triviais.

