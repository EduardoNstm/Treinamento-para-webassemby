# RELATÓRIO TÉCNICO — TAREFA 4
## Otimização de Código C com LLVM / Clang e Análise de Níveis de Compilação

- **Instituição:** Jala University
- **Curso:** Engenharia de Software
- **Disciplina:** Linguagens de Programação
- **Estudante:** Eduardo Nascimento do Monte
- **Ambiente de Experimento:** Debian GNU/Linux x86_64, Compilador Clang versão 19.1.7 (LLVM 19.1.7), Binutils (size, objdump)

---

## 1. Descrição dos Programas Originais e Redundâncias Incluídas

O objetivo deste experimento consiste em avaliar experimentalmente a atuação do pipeline de otimização da infraestrutura **LLVM / Clang**, observando como o compilador reescreve a Representação Intermediária (LLVM IR) e emite instruções em código de montagem (*assembly*) x86-64 a partir de códigos-fonte em C que possuem redundâncias propositais.

Foram desenvolvidos e analisados dois programas independentes:

### 1.1 Programa 1 — Redundâncias Aritméticas e Expressões Simplificáveis (`programa1_aritmetica.c`)

O primeiro programa modela uma função pura (`calcular`) que recebe dois parâmetros inteiros (`a` e `b`) e executa uma sequência de passos aritméticos intercalados por redundâncias:

```c
int calcular(int a, int b) {
    int x = a + b;
    int y = a + b;      // cálculo redundante (subexpressão idêntica a x)
    int z = x - b;      // inversão da adição (z = a)
    int w = z + b;      // re-adição do termo b (w = a + b)
    int r = w - b + y;  // expressão simplificável: (a + b) - b + (a + b) = 2a + b
    return r;
}
```

#### Análise Algébrica e Dedução Formal:
1. $x = a + b$
2. $y = a + b$: redundância idêntica a $x$. O compilador pode aplicar *Common Subexpression Elimination* (CSE) para reutilizar o valor de $x$ em vez de recalcular a soma.
3. $z = x - b = (a + b) - b = a$: a operação desfaz a adição anterior.
4. $w = z + b = a + b$: re-soma a constante/variável $b$.
5. $r = w - b + y = (a + b) - b + (a + b) = a + a + b = 2a + b$:
   - Para as entradas fornecidas na função `main` ($a = 10, b = 4$):
   $$\text{Resultado} = 2(10) + 4 = 24$$

Além das redundâncias locais na função, a função `main` invoca `calcular(10, 4)` passando literais constantes. Isso abre oportunidade para otimizações interprocedurais, tais como *Inlining* (incorporação direta da função) e *Constant Folding* (avaliação do resultado inteiro em tempo de compilação).

---

### 1.2 Programa 2 — Laço Iterativo e Redundâncias em Estruturas de Repetição (`programa2_loop.c`)

O segundo programa avalia a capacidade do compilador em analisar laços de repetição (*loops*), dependências de dados inter-iterativas e variáveis de indução escalar:

```c
int main() {
    int suma = 0;
    for (int i = 0; i < 1000000; i++) {
        int a = i + 10;
        int b = a - 10;      // b = (i + 10) - 10 = i
        int c = b + 10;      // c = i + 10
        suma += c - 10;      // suma += (i + 10) - 10  ==>  suma += i
    }
    printf("Suma: %d\n", suma);
    return 0;
}
```

#### Análise Algébrica e Comportamento de Overflow:
1. Em cada iteração $i \in [0, 999.999]$, a cadeia aritmética $a \to b \to c \to (c - 10)$ cancela algebricamente todos os deslocamentos constantes $+10$ e $-10$. O corpo do loop reduz-se a:
   $$\text{suma} \leftarrow \text{suma} + i$$
2. O total acumulado corresponde à soma dos termos de uma Progressão Aritmética (PA) de razão 1:
   $$\sum_{i=0}^{999.999} i = \frac{(999.999 \times 1.000.000)}{2} = 499.999.500.000$$
3. Dado que a variável `suma` é um inteiro de 32 bits com sinal (`int`), o valor $499.999.500.000$ excede o limite máximo representável ($2^{31}-1 = 2.147.483.647$), ocorrendo overflow conforme a representação em complemento de dois da arquitetura:
   $$499.999.500.000 \pmod{2^{32}} = 1.783.293.664$$
   Portanto, a saída correta e previsível é exatamente `Suma: 1783293664`.

---

## 2. Tabela Comparativa dos Binários Gerados

Abaixo apresenta-se a tabela comparativa preenchida a partir da compilação de ambos os programas com os seis níveis de otimização do Clang/LLVM (`-O0`, `-O1`, `-O2`, `-O3`, `-Os`, `-Oz`).

As medições de tamanho foram obtidas diretamente com o utilitário binário `size` (analisando as seções ELF `.text`, `.data`, `.bss`) e `ls -lh`.

| Nível | Propósito | Tamanho do Binário (P1 / P2)<br>*(Seção `.text` / Total dec)* | Mudanças Observadas no Código Gerado | Comentário Técnico |
|---|---|---|---|---|
| **`-O0`** | **Sem otimização**<br>(Compilação rápida e depuração total) | **P1:** 1472 bytes (text) / 2064 (dec)<br>**P2:** 1408 bytes (text) / 2000 (dec) | Todo cálculo intermediário gera instruções explícitas na pilha (`alloca`, `movl`, `addl`, `subl`). Em P2, o laço de 1 milhão de repetições é gerado integralmente com saltos condicionais (`jmp`/`jge`) e acessos repetidos à RAM. | Tradução direta e literal do código C para assembly. Nenhuma redundância é eliminada. Mantém mapeamento exato linha-a-instrução para permitir depuração com `gdb`, porém gera código massivamente ineficiente em tempo e espaço. |
| **`-O1`** | **Otimização básica**<br>(Redução de tamanho e tempo de CPU sem custo alto de compilação) | **P1:** 1360 bytes (text) / 1952 (dec)<br>**P2:** 1311 bytes (text) / 1903 (dec) | Em P1, a função `calcular` tem redundâncias eliminadas via CSE e DCE, sendo simplificada para a expressão `2*a + b`. Na `main`, o compilador resolve o resultado em tempo de compilação (`movl $24, %esi`). Em P2, a análise de indução escalar (SCEV) computa o loop em $O(1)$. | **Redução imediata de 112 bytes** de instruções de máquina em P1 e **97 bytes** em P2. Elimina acessos à pilha, aproveita registradores e reconhece variáveis invariantes. |
| **`-O2`** | **Otimização forte**<br>(Padrão industrial para código de produção) | **P1:** 1360 bytes (text) / 1952 (dec)<br>**P2:** 1311 bytes (text) / 1903 (dec) | A função `calcular` é compilada em uma única instrução de endereçamento x86-64: `leal (%rsi,%rdi,2), %eax`. Em P2, o loop foi inteiramente erradicado: a constante pré-calculada `1783293664` é injetada diretamente na chamada do `printf`. | Habilita análises globais avançadas (CSE global, propagação de cópias, alinhamento de blocos básicos). Não houve inflação de código em relação ao `-O1` porque a lógica pura pôde ser dobrada analiticamente sem desenrolar loops. |
| **`-O3`** | **Otimização agressiva**<br>(Foco exclusivo em velocidade de execução) | **P1:** 1360 bytes (text) / 1952 (dec)<br>**P2:** 1311 bytes (text) / 1903 (dec) | Gera o mesmo código binário enxuto que `-O2` para estes programas, pois ambos os problemas foram resolvidos em complexidade constante $O(1)$ na fase de representação intermediária (*middle-end*). | Em cenários mais complexos (como matrizes e processamento vetorial), `-O3` realizaria vetorização SIMD (AVX/SSE) e desenrolamento agressivo de laços (*loop unrolling*), o que aumentaria a seção `.text`. Aqui, a eliminação matemática total do laço tornou desnecessária a vetorização. |
| **`-Os`** | **Otimiza para tamanho**<br>(Equilíbrio entre redução de bytes e desempenho) | **P1:** 1344 bytes (text) / 1936 (dec)<br>**P2:** 1307 bytes (text) / 1899 (dec) | Desativa otimizações que expandem código (como *inlining* massivo e desenrolamento). Aplica seleção de instruções compactas. Em P1, atinge **1344 bytes** (o menor `.text` entre as opções padrão). | Ideal para sistemas com restrição de memória flash/ROM onde o código ainda precisa de boa velocidade de execução. Menor que `-O2` em 16 bytes em P1. |
| **`-Oz`** | **Minimiza o tamanho estritamente**<br>(Redução extrema de código binário) | **P1:** 1350 bytes (text) / 1942 (dec)<br>**P2:** 1307 bytes (text) / 1899 (dec) | Substitui instruções padrão de carregamento por sequências alternativas de opcodes menores. Por exemplo, substitui `movl $24, %esi` (5 bytes) por `pushq $24; popq %rsi` (3 bytes de opcode). | Foco total em pegada de código mínima para microcontroladores ou firmware crítico. Embora o opcode individual seja menor, pequenas variações no alinhamento de seções ELF podem alterar marginalmente o total medido pelo linker. |

---

## 3. Análise Mecânica das Otimizações Aplicadas

A inspeção do Código Intermediário LLVM IR (`.ll`) e do Assembly x86-64 (`.s`) revela como os algoritmos clássicos de compiladores atuaram sobre o código:

### 3.1 Eliminação de Subexpressões Comuns (*Common Subexpression Elimination - CSE*)
No Programa 1, sob `-O0`, a expressão `a + b` é avaliada duas vezes em blocos de memória separados na pilha:
```llvm
; LLVM IR em -O0
%12 = add nsw i32 %10, %11    ; cálculo de x
store i32 %12, ptr %5, align 4
%15 = add nsw i32 %13, %14    ; cálculo redundante de y (idêntico a x)
store i32 %15, ptr %6, align 4
```
A partir de `-O1`, o algoritmo de CSE do LLVM reconhece que os operandos não sofreram mutação e unifica as duas operações em um único nó da árvore de sintaxe, eliminando a instrução redundante.

---

### 3.2 Dobramento e Propagação de Constantes (*Constant Folding & Constant Propagation*)
Na função `main` do Programa 1, as variáveis `a = 10` e `b = 4` são literais conhecidos em tempo de compilação.
- Em `-O0`: o assembly aloca espaço na pilha, empilha os argumentos em `%edi` e `%esi` e dispara uma instrução `callq calcular`.
- Em `-O2`: o compilador propaga as constantes para dentro da expressão simplificada ($2 \times 10 + 4 = 24$) e substitui toda a computação em tempo de execução por um valor imediato:
```assembly
# Assembly em -O2 (programa1_aritmetica.s)
main:
    pushq   %rax
    leaq    .L.str(%rip), %rdi
    movl    $24, %esi               # Resultado 24 já resolvido na compilação!
    xorl    %eax, %eax
    callq   printf@PLT
    xorl    %eax, %eax
    popq    %rcx
    retq
```
A chamada à função `calcular` foi completamente eliminada em `main`, poupando a criação de *stack frame*, salvamento de ponteiros de base e saltos de instrução.

---

### 3.3 Síntese Algébrica via Instrução Especializada x86-64 (`LEA`)
Mesmo quando mantida como função isolada, a rotina `calcular(a, b)` sofreu uma transformação notável. Em `-O0`, a função continha 28 linhas de assembly, realizando 7 leituras e 7 gravações na memória da pilha (`-4(%rbp)` a `-28(%rbp)`).

Em `-O2`, o compilador percebeu algebricamente que:
$$r = w - b + y = 2a + b$$
Como o registrador `%rdi` armazena o parâmetro `a` e `%rsi` armazena `b`, o compilador sintetizou toda a função em uma **única instrução de máquina**:
```assembly
# Assembly em -O2 da função calcular
calcular:
    leal    (%rsi,%rdi,2), %eax     # EAX = rsi + (rdi * 2)  ==>  b + 2*a
    retq
```
A instrução `lea` (*Load Effective Address*) utiliza a Unidade de Geração de Endereços (AGU) da CPU para realizar uma multiplicação por 2 (deslocamento de 1 bit) somada a outro registrador em **um único ciclo de clock**, sem utilizar a Unidade Lógica e Aritmética (ALU) convencional e sem tocar na memória.

---

### 3.4 Reconhecimento de Variável de Indução e Eliminação de Laço (*Scalar Evolution - SCEV*)
No Programa 2, o laço executa 1.000.000 de iterações.
- Em `-O0`: a cada iteração são executados 6 comandos `movl`, 2 adições e 2 subtrações, totalizando mais de **15 milhões de instruções de máquina** executadas na CPU.
- Em `-O2` e `-O3`: o analisador de indução escalar do LLVM (*Scalar Evolution*) identificou que o acumulador seguia a fórmula analítica fechada de uma progressão aritmética com limites estáticos conhecidos. Em vez de emitir o loop ou vetorizá-lo via SIMD, o LLVM resolveu o somatório em tempo de compilação:
```llvm
; LLVM IR em -O2 (programa2_loop.ll)
define dso_local noundef i32 @main() local_unnamed_addr #0 {
  %1 = tail call i32 (ptr, ...) @printf(ptr noundef nonnull dereferenceable(1) @.str, i32 noundef 1783293664)
  ret i32 0
}
```
A complexidade de tempo de execução passou de $O(N)$ para $O(1)$, reduzindo o tempo de processamento a nanossegundos.

---

### 3.5 Micro-Otimização de Opcodes no Nível `-Oz`
Comparando o assembly gerado em `-Os` contra `-Oz`, observa-se uma técnica refinada de compressão de instruções x86-64:
- No nível `-Os`:
  ```assembly
  movl    $24, %esi     # Codificação em bytes: BE 18 00 00 00 (5 bytes)
  ```
- No nível `-Oz`:
  ```assembly
  pushq   $24           # Codificação em bytes: 6A 18 (2 bytes)
  popq    %rsi          # Codificação em bytes: 5E    (1 byte)
  ```
O Clang trocou uma única instrução de movimentação imediata de 5 bytes por um par `push/pop` que consome apenas **3 bytes** no binário final. Embora a sequência `push/pop` utilize a pilha na memória cache L1 e possa ser ligeiramente mais lenta na CPU, ela reduz o tamanho do executável em exatamente 2 bytes, cumprindo rigorosamente a meta do nível `-Oz`.

---

## 4. Evidências Práticas da Compilação e Execução

### 4.1 Evidência 1 — Compilação e Geração de Artefatos LLVM IR e Assembly
Abaixo está o registro da compilação dos programas em todos os níveis solicitados, bem como a emissão dos arquivos `.ll` e `.s`:

![Print do terminal com compilação completa](evidencias/print-terminal-compilacao.png)

---

### 4.2 Evidência 2 — Inspeção Comparativa de Tamanho dos Binários (`size` e `ls`)
O utilitário `size` evidencia a redução imediata da seção de instruções (`.text`) entre o código não otimizado (`-O0`) e os níveis otimizados:

![Print do terminal com medição de tamanho dos binários](evidencias/print-terminal-size.png)

---

### 4.3 Evidência 3 — Execução dos Binários e Validação dos Resultados
Os testes confirmam que todos os binários gerados produziram exatamente os resultados esperados (`24` e `1783293664`), demonstrando a preservação estrita da semântica original do programa:

![Print do terminal com execução dos binários](evidencias/print-terminal-execucao.png)

---

### 4.4 Evidência 4 — Análise Comparativa do Assembly Gerado (`-O0` vs `-O2`)
A comparação direta demonstra a redução drástica de complexidade, evidenciando a substituição de dezenas de instruções de pilha por uma única instrução `leal`:

![Print do terminal com análise comparativa de assembly](evidencias/print-terminal-analise-assembly.png)

---

## 5. Conclusão: Qual Nível de Otimização é Mais Conveniente e Por Quê?

A partir das evidências teóricas e empíricas coletadas neste experimento, conclui-se que o nível de otimização mais conveniente para este caso e para a grande maioria das aplicações gerais de software é o **`-O2`**.

### Justificativas Técnicas:

1. **Eficiência Assintótica Máxima com Complexidade $O(1)$:**
   O nível `-O2` aplicou todas as transformações de maior impacto: *Common Subexpression Elimination* (CSE), *Dead Code Elimination* (DCE), *Constant Propagation* e *Scalar Evolution* no laço. Ele transformou uma repetição de 1 milhão de passos em uma única constante carregada em registrador, atingindo ganho de desempenho máximo.
2. **Equilíbrio Entre Tempo de Compilação e Desempenho:**
   Enquanto o `-O3` habilita algoritmos de busca mais agressivos (como tentativas pesadas de vetorização e fusão de laços) que aumentam o tempo de compilação sem gerar ganho prático nestes códigos, o `-O2` mantém uma compilação rápida e estável.
3. **Controle de *Code Bloat* (Inflação de Código):**
   Diferente do `-O3`, que pode desenrolar laços indiscriminadamente duplicando código em binários maiores, o `-O2` atinge tamanhos compactos de seção `.text` mantendo alta localidade de referência na memória cache de instruções (L1i).
4. **Distinção para Cenários Especiais:**
   - **Para desenvolvimento e depuração:** O nível **`-O0`** continua sendo indispensável exclusivamente durante a fase de escrita de código, pois é o único que preserva o mapeamento de variáveis locais na pilha para inspeção fiel no depurador (`gdb` / `lldb`).
   - **Para sistemas embarcados e IoT:** Caso o sistema de destino possua memória Flash extremamente reduzida (microcontroladores de 16 ou 32 KB), o nível **`-Os`** ou **`-Oz`** seria o mais adequado para garantir que o binário caiba no hardware alvo.

Portanto, **`-O2` é a escolha padrão ideal**, oferecendo o melhor compromisso entre código altamente otimizado, segurança na compilação e máximo desempenho em execução.
