# JALA UNIVERSITY

## SOFTWARE ENGINEERING

### LINGUAGEM DE PROGRAMAÇÃO

**EDUARDO NASCIMENTO DO MONTE**

**TAREFA 3 — REGISTRO DE CONSUMIDORES E COMPARAÇÃO DE PARADIGMAS DE PROGRAMAÇÃO**

---

## SUMÁRIO

1. [Objetivo e Contextualização Teórica](#1-objetivo-e-contextualizacao-teorica)
   - 1.1 [O Domínio do Problema](#11-o-dominio-do-problema)
   - 1.2 [Fundamentação dos Paradigmas: Estruturado vs. Orientado a Objetos](#12-fundamentacao-dos-paradigmas-estruturado-vs-orientado-a-objetos)
2. [Modelagem e Implementação Técnica](#2-modelagem-e-implementacao-tecnica)
   - 2.1 [Abordagem Estruturada (Procedural)](#21-abordagem-estruturada-procedural)
   - 2.2 [Abordagem Orientada a Objetos (OO)](#22-abordagem-orientada-a-objetos-oo)
3. [Resultados da Execução e Evidências Visuais](#3-resultados-da-execucao-e-evidencias-visuais)
4. [Análise Comparativa e Respostas às Perguntas do Enunciado](#4-analise-comparativa-e-respostas-as-perguntas-do-enunciado)
   - 4.1 [Onde os dados são armazenados em cada solução?](#41-onde-os-dados-sao-armazenados-em-cada-solucao)
   - 4.2 [Onde o comportamento do programa é definido em cada solução?](#42-onde-o-comportamento-do-programa-e-definido-em-cada-solucao)
   - 4.3 [Qual solução é mais fácil de estender caso seja adicionado o atributo email?](#43-qual-solucao-e-mais-facil-de-estender-caso-seja-adicionado-o-atributo-email)
   - 4.4 [Qual solução se mostra mais clara se o sistema crescer e receber novas operações?](#44-qual-solucao-se-mostra-mais-clara-se-o-sistema-crescer-e-receber-novas-operacoes)
   - 4.5 [Vantagens e Desvantagens Observadas em Cada Paradigma](#45-vantagens-e-desvantagens-observadas-em-cada-paradigma)
5. [Discussão Arquitetural e Critérios de Escolha na Engenharia de Software](#5-discussao-arquitetural-e-criterios-de-escolha-na-engenharia-de-software)
6. [Conclusão](#6-conclusao)
7. [Estrutura de Arquivos da Atividade](#7-estrutura-de-arquivos-da-atividade)

---

# 1. Objetivo e Contextualização Teórica

## 1.1 O Domínio do Problema

O objetivo central desta atividade foi projetar, implementar e contrastar duas soluções para um sistema corporativo de cadastro de consumidores sob dois paradigmas fundamentais da ciência da computação: o **paradigma estruturado (procedural)** e o **paradigma orientado a objetos (OO)**.

O domínio do sistema exige o gerenciamento de registros de consumidores contendo três atributos mandatórios:
- **Nome:** identificação textual do consumidor.
- **Endereço:** logradouro e numeração do domicílio.
- **Cidade:** município de residência para agrupamento regional.

Sobre esse modelo de dados, o sistema deve garantir suporte irrestrito a três operações de negócio:
1. **Registro:** inclusão de um novo consumidor na base de dados.
2. **Listagem Geral:** recuperação e formatação legível de todos os registros armazenados.
3. **Consulta Filtrada:** busca determinística e filtragem de consumidores por município, sem sensibilidade a maiúsculas e minúsculas (*case-insensitive*).

A linguagem adotada foi **Python 3.13**, por se tratar de uma linguagem multiparadigma que oferece suporte idiomático tanto à manipulação imperativa de dados estruturados quanto aos conceitos avançados de orientação a objetos (encapsulamento estrito via propriedades, métodos mágicos e tipagem estática opcional).

---

## 1.2 Fundamentação dos Paradigmas: Estruturado vs. Orientado a Objetos

A distinção entre as abordagens não é meramente sintática; ela reside no modelo mental de decomposição do problema:

- **Paradigma Estruturado (Procedural):** Baseia-se no modelo clássico de von Neumann e na tese de Niklaus Wirth (*Algoritmos + Estruturas de Dados = Programas*). O sistema é decomposto em uma sequência de transformações e procedimentos (*top-down*). Os dados são estruturas passivas que transitam como parâmetros através de funções autônomas. A separação entre estado e comportamento é explícita.
- **Paradigma Orientado a Objetos (OO):** Baseia-se na teoria dos tipos abstratos de dados e no modelo conceitual de Alan Kay. O sistema é decomposto em uma rede de entidades autônomas (*objetos*) que combinam **estado (atributos)**, **comportamento (métodos)** e **identidade única**. Os dados são protegidos por uma interface pública, e o sistema opera mediante delegação de responsabilidades e troca de mensagens.

---

# 2. Modelagem e Implementação Técnica

Para garantir a validade experimental da comparação, as duas implementações foram submetidas ao mesmo fluxo de dados de entrada:
- Quatro registros de consumidores distribuídos entre três cidades distintas:
  1. *Ana Silva* — Rua das Flores, 120 (São Paulo)
  2. *Carlos Oliveira* — Av. Central, 450 (Belo Horizonte)
  3. *Beatriz Costa* — Rua Bahia, 88 (São Paulo)
  4. *Daniel Santos* — Praça da Sé, 10 (Rio de Janeiro)

---

## 2.1 Abordagem Estruturada (Procedural)

No arquivo [`consumidores_estruturado.py`](consumidores_estruturado.py), o sistema é construído inteiramente com coleções nativas (`list` e `dict`) governadas por funções puras e procedimentos imperativos:

```
+-------------------------------------------------------------------+
|                        MÓDULO PROCEDURAL                          |
|                                                                   |
|   Dados (Passivos):                                               |
|     banco_consumidores = [                                        |
|       {"nome": "Ana", "endereco": "...", "cidade": "SP"}, ...     |
|     ]                                                             |
|                                                                   |
|   Comportamentos (Funções Livres):                                |
|     - criar_consumidor(...)               -> dict                 |
|     - registrar_consumidor(lista, dict)   -> void                 |
|     - formatar_consumidor(dict)           -> str                  |
|     - exibir_consumidores(lista)          -> void                 |
|     - buscar_consumidores_por_cidade(...) -> list[dict]           |
+-------------------------------------------------------------------+
```

### Análise das Responsabilidades Técnicas

| Função / Elemento | Tipo | Entrada | Saída | Papel no Sistema |
|---|---|---|---|---|
| `criar_consumidor` | Função de fábrica | `nome: str, endereco: str, cidade: str` | `dict` | Instancia e devolve um mapa associativo com os campos definidos. Não impõe validação de esquema em tempo de compilação. |
| `registrar_consumidor` | Procedimento | `lista_consumidores: list, consumidor: dict` | `None` | Modifica a lista global ou repassada, anexando o novo registro no final da coleção via mutação direta. |
| `formatar_consumidor` | Função de projeção | `consumidor: dict` | `str` | Acessa as chaves do dicionário por literais string (`['nome']`, `['endereco']`, `['cidade']`) e concatena a linha de apresentação. |
| `exibir_consumidores` | Procedimento de E/S | `lista_consumidores: list` | `None` | Percorre a coleção iterativamente e imprime o resultado de cada formatação no console. |
| `buscar_consumidores_por_cidade` | Função de filtro | `lista_consumidores: list, cidade_busca: str` | `list` | Executa varredura linear $O(N)$ sobre a lista, filtrando dicionários cuja chave `'cidade'` coincida sem distinção de caixa. |

### Limitações Estruturais Observadas no Código:
1. **Acoplamento Semântico Forte aos Nomes das Chaves:** Se a chave `'endereco'` for renomeada para `'logradouro'` na criação, todas as funções subsequentes (`formatar_consumidor`, buscas) falharão silenciosamente ou lançarão `KeyError` em tempo de execução.
2. **Ausência de Invariantes de Estado:** Qualquer parte do código tem permissão para alterar, deletar chaves ou inserir tipos inválidos (ex: atribuir um número inteiro para o campo `'nome'`) diretamente dentro do dicionário, pois não há barreira de proteção de acesso.

---

## 2.2 Abordagem Orientada a Objetos (OO)

No arquivo [`consumidores_oo.py`](consumidores_oo.py), o problema foi decomposto segundo o princípio de **responsabilidade única (SRP)** e o padrão **Information Expert** do GRASP:

```
+-------------------------------------------------------------------+
|                            DOMÍNIO OO                             |
|                                                                   |
|  +----------------------------------+                             |
|  |           Consumidor             |                             |
|  +----------------------------------+                             |
|  | - _nome: str                     |                             |
|  | - _endereco: str                 |                             |
|  | - _cidade: str                   |                             |
|  +----------------------------------+                             |
|  | + nome: str (@property)          |                             |
|  | + endereco: str (@property)      |                             |
|  | + cidade: str (@property)        |                             |
|  | + reside_em(cidade: str): bool   |                             |
|  | + formatar_dados(): str          |                             |
|  +----------------------------------+                             |
|                   ^                                               |
|                   | agrega / gerencia                             |
|  +----------------------------------+                             |
|  |       CadastroConsumidores       |                             |
|  +----------------------------------+                             |
|  | - _consumidores: List[Consumidor]|                             |
|  +----------------------------------+                             |
|  | + registrar(c: Consumidor): void |                             |
|  | + total(): int                   |                             |
|  | + listar_todos(): void           |                             |
|  | + buscar_por_cidade(cid): List   |                             |
|  +----------------------------------+                             |
+-------------------------------------------------------------------+
```

### Análise das Responsabilidades Técnicas

| Classe / Método | Visibilidade | Assinatura | Papel Arquitetural e Benefício Técnico |
|---|---|---|---|
| `Consumidor.__init__` | Construtor | `(nome, endereco, cidade)` | Garante a integridade imediata da entidade no nascimento: higieniza espaços excedentes com `.strip()` e inicializa os atributos privados. |
| `@property (nome, endereco, cidade)` | Leitura pública | `@property -> str` | Implementa o princípio do encapsulamento estrito: permite acesso a leitura sem expor a variável interna à sobrescrita acidental. |
| `Consumidor.reside_em` | Método de domínio | `(cidade: str) -> bool` | Aplica o princípio **Tell, Don't Ask**: em vez de um código externo inspecionar a cidade do consumidor, o consumidor responde se pertence ao critério de busca. |
| `Consumidor.formatar_dados` | Método de apresentação | `() -> str` | Auto-representação: a entidade detém o conhecimento exclusivo de como suas propriedades devem ser transformadas em texto. |
| `CadastroConsumidores.registrar` | Método de serviço | `(consumidor: Consumidor)` | Defesa de tipos em tempo de execução: valida com `isinstance` antes de aceitar a inclusão, impedindo corrupção do repositório por elementos espúrios. |
| `CadastroConsumidores.buscar_por_cidade` | Método de consulta | `(cidade: str) -> List[Consumidor]` | Encapsula o algoritmo de busca e delega a validação de cada item ao método `reside_em` do próprio objeto. |

---

# 3. Resultados da Execução e Evidências Visuais

Ambas as versões foram submetidas ao mesmo cenário de testes, processando a inclusão dos 4 registros e a subsequente consulta de consumidores residentes em `"São Paulo"`. 

O resultado funcional foi rigorosamente idêntico: ambas identificaram com precisão os registros de **Ana Silva** e **Beatriz Costa**, demonstrando que a divergência entre os paradigmas reside na **arquitetura interna e manutenibilidade**, e não na capacidade de computação final do algoritmo.

### Print de Terminal — Solução Estruturada
Abaixo está o registro da execução do script estruturado no terminal Linux:

![Print da Execução Estruturada](evidencias/print-terminal-estruturado.png)

- Log da saída em texto puro: [`evidencias/saida-estruturado.txt`](evidencias/saida-estruturado.txt).

---

### Print de Terminal — Solução Orientada a Objetos
Abaixo está o registro da execução do script orientado a objetos no terminal Linux:

![Print da Execução Orientada a Objetos](evidencias/print-terminal-oo.png)

- Log da saída em texto puro: [`evidencias/saida-oo.txt`](evidencias/saida-oo.txt).

---

# 4. Análise Comparativa e Respostas às Perguntas do Enunciado

## 4.1 Onde os dados são armazenados em cada solução?

### Na Solução Estruturada:
Os dados residem em **estruturas de dados anônimas e passivas**, especificamente mapas de dispersão genéricos (`dict`) armazenados sequencialmente dentro de uma lista nativa (`list`). 

Do ponto de vista de gerenciamento de memória e arquitetura:
- Os dados são completamente abertos e acessíveis globalmente ou através de qualquer escopo que receba a referência da lista (`banco_consumidores`).
- Não existe uma fronteira que impeça uma função de modificar arbitrariamente o valor de uma chave (ex: `c["cidade"] = 12345`) ou deletar uma chave obrigatória via `del c["nome"]`.
- Os dados não possuem identidade intrínseca além da sua posição no array ou do endereço do objeto dicionário no Heap do interpretador.

### Na Solução Orientada a Objetos:
Os dados são armazenados como **atributos de estado encapsulados dentro do espaço de endereçamento de instâncias da classe `Consumidor`** (`self._nome`, `self._endereco`, `self._cidade`).

Do ponto de vista de arquitetura:
- O estado é isolado. As variáveis privadas (prefixadas por convenção com `_`) não são expostas para manipulação externa direta.
- A coleção de instâncias não fica flutuando como uma lista solta no módulo; ela reside como o atributo privado `self._consumidores` no escopo da classe de serviço `CadastroConsumidores`.
- O acesso aos dados é mediado por interfaces explícitas: propriedades de somente leitura (`@property`) ou métodos de consulta. Isso garante a preservação dos invariantes de domínio e impede corrupção de estado por partes externas do sistema.

---

## 4.2 Onde o comportamento do programa é definido em cada solução?

### Na Solução Estruturada:
O comportamento é definido em **funções isoladas no escopo do módulo** (`registrar_consumidor`, `exibir_consumidores`, `buscar_consumidores_por_cidade`).

Implicações técnicas desta abordagem:
- **Separação Artificial entre Ação e Estado:** As funções são motores de processamento que precisam receber a estrutura de dados bruta a cada invocação como parâmetro explícito (`def buscar_consumidores_por_cidade(lista_consumidores, cidade)`).
- **Violação da Lei de Demeter / Acoplamento Interno:** As funções de negócio são obrigadas a conhecer a anatomia estrutural interna do dado — elas sabem que existe uma chave string chamada `"cidade"` e que ela guarda uma string. Se essa convenção for quebrada na origem, as funções procedurais entram em colapso.

### Na Solução Orientada a Objetos:
O comportamento é definido **dentro das classes especializadas, colocalizado com os dados que manipula**:

Implicações técnicas desta abordagem:
- **Princípio da Localidade e Especialista da Informação (*Information Expert*):** 
  - A lógica de verificar se um consumidor reside em determinado município reside na classe `Consumidor` (`def reside_em(self, cidade: str) -> bool`). A classe `CadastroConsumidores` não precisa inspecionar atributos internos; ela simplesmente envia a mensagem `c.reside_em(cidade)`.
  - A lógica de formatar a exibição pertence ao próprio `Consumidor` (`formatar_dados`), aplicando o princípio de que cada entidade é responsável por sua própria projeção textual.
- **Coordenação em Camadas:** A classe `CadastroConsumidores` limita-se a orquestrar as coleções, delegando a cada elemento filho a execução das regras locais.

---

## 4.3 Qual solução é mais fácil de estender caso seja adicionado o atributo email?

A **solução Orientada a Objetos** é comprovadamente superior em facilidade de extensão, segurança de tipos e isolamento contra regressões (*Open/Closed Principle - OCP*).

### Análise de Impacto na Solução Orientada a Objetos:
Para introduzir o atributo `email`, as modificações ficam **estritamente confinadas à classe `Consumidor`**:
1. Adiciona-se o parâmetro no construtor:
   ```python
   def __init__(self, nome: str, endereco: str, cidade: str, email: str = "") -> None:
       self._nome = nome.strip()
       self._endereco = endereco.strip()
       self._cidade = cidade.strip()
       self._email = email.strip()
   ```
2. Adiciona-se a propriedade pública:
   ```python
   @property
   def email(self) -> str:
       return self._email
   ```
3. Atualiza-se o método de auto-formatação:
   ```python
   def formatar_dados(self) -> str:
       return f"- Nome: {self._nome} | Endereço: {self._endereco} | Cidade: {self._cidade} | E-mail: {self._email}"
   ```
- **Impacto Externo Nulo:** A classe `CadastroConsumidores`, as rotinas de busca por cidade e todo o código cliente que já consumia os métodos existentes continuam funcionando sem necessidade de alteração de uma única linha. O uso de um parâmetro padrão (`email: str = ""`) mantém 100% da compatibilidade retroativa com código legado.

### Análise de Impacto na Solução Estruturada:
Na abordagem estruturada, a introdução de `email` deflagra um efeito em cascata por todo o módulo:
1. A função de criação `criar_consumidor` precisa ter sua assinatura alterada para receber o novo campo.
2. A função de projeção `formatar_consumidor` precisa ser reescrita para acessar a nova chave `consumidor['email']`.
3. **Risco Crítico de Falha em Tempo de Execução (*KeyError*):** Se o sistema receber dicionários legados persistidos anteriormente que não possuem a chave `'email'`, qualquer chamada direta a `c['email']` interromperá a execução com exceção de chave não encontrada. Torna-se obrigatório introduzir checagens defensivas com `c.get('email', '')` em múltiplos pontos do código procedural.
4. Caso existissem dezenas de funções procedurais acessando os registros, todas teriam que ser auditadas manualmente para garantir conformidade com o novo esquema.

---

## 4.4 Qual solução se mostra mais clara se o sistema crescer e receber novas operações?

A **solução Orientada a Objetos** preserva a clareza e a modularidade cognitiva de forma incomparavelmente superior à medida que o sistema ganha escala e complexidade.

Considere a expansão do sistema com operações reais de mercado:
- Validação estrita de documentos (CPF/CNPJ).
- Diferenciação entre Pessoa Física e Pessoa Jurídica com regras tributárias distintas.
- Persistência em múltiplos backends (banco de dados SQL, NoSQL ou arquivo JSON).
- Notificação de consumidores por múltiplos canais (E-mail, SMS, WhatsApp).

### Por que a Abordagem Estruturada se Degrada?
- **Proliferação Desordenada de Procedimentos no Escopo Global:** Cada nova operação resulta em funções procedurais adicionais soltas no módulo (`validar_cpf_consumidor`, `calcular_tributo_consumidor`, `exportar_consumidores_json`, `enviar_email_consumidor`).
- **Código Espaguete e Condicionais Acumulativas:** Para diferenciar um consumidor corporativo de um consumidor individual, o código estruturado seria obrigado a inserir blocos condicionais repetitivos em todas as funções:
  ```python
  if c["tipo"] == "PJ":
      # calcula imposto PJ
  elif c["tipo"] == "PF":
      # calcula imposto PF
  ```
  Essa prática viola o Princípio Aberto/Fechado (OCP): toda nova modalidade de cliente força a edição de dezenas de comandos `if/elif` espalhados pelo sistema.

### Por que a Abordagem Orientada a Objetos se Mantém Clara?
- **Divisão Coesa por Camadas e Padrões de Projeto:**
  - A classe `Consumidor` permanece responsável apenas pelas invariantes do indivíduo.
  - A diferenciação entre clientes pode ser modelada de forma elegante via **Herança e Polimorfismo** (`ConsumidorPessoaFisica` e `ConsumidorPessoaJuridica` herdando de uma classe base e implementando seu próprio cálculo de impostos ou validação documental, eliminando condicionais).
  - O armazenamento pode ser abstraído em interfaces de repositório (*Repository Pattern*), separando a lógica de negócio do mecanismo de persistência.
  - O código permanece compreensível porque o desenvolvedor precisa raciocinar apenas sobre a classe em que está trabalhando, sem temer efeitos colaterais globais.

---

## 4.5 Vantagens e Desvantagens Observadas em Cada Paradigma

A matriz comparativa a seguir analisa os dois paradigmas sob critérios consolidados da engenharia de software:

| Critério Técnico | Abordagem Estruturada | Abordagem Orientada a Objetos |
|---|---|---|
| **Modelo Conceitual** | Algoritmos e fluxo de controle operando sobre dados abertos. | Redes de objetos autônomos que cooperam via troca de mensagens. |
| **Encapsulamento** | Inexistente. Dados residem em estruturas de livre leitura e escrita. | Forte. Atributos são privados e protegidos por interfaces formais. |
| **Coesão** | Baixa. Funções de filtro, criação e saída coexistem sem vínculo semântico de classe. | Alta. Métodos pertencem estritamente à entidade cujos dados manipulam. |
| **Acoplamento** | Elevado em relação ao formato do dado (acesso direto a chaves string). | Reduzido. Clientes interagem apenas com contratos públicos e abstrações. |
| **Manutenibilidade a Longo Prazo** | Baixa em projetos grandes; excelente apenas para scripts pequenos. | Alta. Alterações locais têm baixo raio de impacto (*blast radius*). |
| **Complexidade Sintática Inicial** | Mínima. Poucas linhas e curva de aprendizado imediata. | Maior. Exige definição de classes, construtores, decoradores e tipos. |
| **Consumo de Memória / Overhead** | Leve para pequenos volumes (dicionários e listas diretas). | Adiciona pequeno overhead de alocação de classes e tabelas de despacho. |
| **Facilidade de Testabilidade** | Simples para funções puras; difícil quando há mutação de listas compartilhadas. | Excelente. Permite aplicar injeção de dependência e criação de objetos *Mock*. |

### Síntese de Prós e Contras:

#### Paradigma Estruturado:
- **Vantagens:**
  - Baixíssimo atrito cognitivo inicial e velocidade extrema de prototipação.
  - Ideal para scripts utilitários de sistema operacional, ferramentas de migração de dados e tarefas analíticas lineares (como scripts de automação ou pipelines de processamento ETL simples).
- **Desvantagens:**
  - Insegurança de tipos e fragilidade de esquema de dados.
  - Rápida deterioração arquitetural conforme novas regras de negócio são adicionadas.
  - Ausência de garantias contra mutações de estado concorrentes ou inválidas.

#### Paradigma Orientado a Objetos:
- **Vantagens:**
  - Alta capacidade de expressar regras de negócio complexas e dinâmicas através de abstrações ricas.
  - Proteção estrita do ciclo de vida dos dados via encapsulamento.
  - Reutilização sofisticada de código por meio de composição, herança e polimorfismo.
  - Suporte nativo a padrões de projeto consolidados pela indústria (GoF).
- **Desvantagens:**
  - Maior verbosidade para problemas simples e triviais (*over-engineering* se aplicado onde um script de 10 linhas bastaria).
  - Curva de aprendizado mais íngreme para definição correta de fronteiras de responsabilidade.

---

# 5. Discussão Arquitetural e Critérios de Escolha na Engenharia de Software

A escolha entre os paradigmas não deve ser pautada por preferências subjetivas, mas sim pelos requisitos não-funcionais e pelo ciclo de vida esperado do software:

```
                          MATRIZ DE DECISÃO DE PARADIGMA
                                        │
             ┌──────────────────────────┴──────────────────────────┐
             ▼                                                     ▼
   [ Paradigma Estruturado ]                             [ Orientação a Objetos ]
   ─────────────────────────                             ────────────────────────
   • Scripts utilitários de CLI                          • Sistemas de Gestão e ERPs
   • Pipelines de transformação de dados                 • Microsserviços e APIs corporativas
   • Vida útil curta ou escopo estático                  • Vida útil longa com requisitos mutáveis
   • Baixa complexidade de regras de negócio             • Domínios ricos e lógica de negócio densa
   • Equipes pequenas ou tarefas individuais             • Múltiplas equipes colaborando no mesmo código
```

Em um ambiente de engenharia de software moderno, a dicotomia rígida cede espaço ao pragmatismo: linguagens modernas como Python, TypeScript, Rust e C# incentivam o uso de abordagens estruturadas/funcionais para transformações puras de dados e orientação a objetos para modelagem do núcleo de negócio e serviços de infraestrutura.

---

# 6. Conclusão

A execução desta tarefa permitiu comprovar empiricamente a distinção entre **manipular dados de forma imperativa** e **modelar um ecossistema orientado a objetos**:

1. Para a demanda imediata de registrar e consultar apenas quatro registros estáticos, a **solução estruturada** atingiu o objetivo com menor quantidade de código inicial. Contudo, evidenciou sua fragilidade estrutural: qualquer evolução no contrato dos dados (como o atributo `email`) expõe o código a riscos reais de quebra generalizada.
2. A **solução orientada a objetos**, embora tenha exigido um investimento ligeiramente superior de linhas para modelar as classes `Consumidor` e `CadastroConsumidores`, demonstrou ser o único modelo sustentável para engenharia de software profissional. Ela garante encapsulamento estrito, confere robustez contra dados corrompidos, isola os pontos de extensão e assegura que a adição de novas regras de negócio ocorra de forma previsível e modular.

---

# 7. Estrutura de Arquivos da Atividade

A pasta [`tarefas/tarefa3`](.) contém todos os artefatos técnicos desenvolvidos e testados:

- [`consumidores_estruturado.py`](consumidores_estruturado.py): Código-fonte completo da implementação estruturada com dicionários e listas.
- [`consumidores_oo.py`](consumidores_oo.py): Código-fonte completo da implementação orientada a objetos com as classes `Consumidor` e `CadastroConsumidores`.
- [`README.md`](README.md): Guia com instruções de execução e síntese das respostas.
- [`relatorio.md`](relatorio.md): Este relatório técnico detalhado e fundamentado.
- [`evidencias/print-terminal-estruturado.png`](evidencias/print-terminal-estruturado.png): Print real de terminal da versão estruturada.
- [`evidencias/print-terminal-oo.png`](evidencias/print-terminal-oo.png): Print real de terminal da versão orientada a objetos.
- [`evidencias/saida-estruturado.txt`](evidencias/saida-estruturado.txt): Saída padrão observada em formato texto puro da versão estruturada.
- [`evidencias/saida-oo.txt`](evidencias/saida-oo.txt): Saída padrão observada em formato texto puro da versão orientada a objetos.
