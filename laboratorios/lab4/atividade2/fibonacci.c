/*
 * Atividade #2 - Microbenchmark JIT vs. AOT
 * Versão AOT (Compilação Ahead-Of-Time com GCC)
 * Disciplina: Linguagem de Programação - Jala University
 * Autor: Eduardo Nascimento do Monte
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

/**
 * Executa o cálculo iterativo de Fibonacci para n termos.
 */
int calcular_fibonacci(int n) {
    int a = 0, b = 1, c;
    for (int i = 2; i <= n; i++) {
        c = a + b;
        a = b;
        b = c;
    }
    return b;
}

int main(int argc, char *argv[]) {
    int n = 40;

    // Modo Benchmark sob carga contínua (se solicitado via argumento)
    if (argc > 1 && strcmp(argv[1], "--benchmark") == 0) {
        int repeticoes_por_lote = 5000000;
        int lotes = 5;
        if (argc > 2) lotes = atoi(argv[2]);

        printf("=== Microbenchmark AOT (C - GCC) ===\n");
        printf("Calculando Fibonacci(%d) em %d lotes de %d repeticoes...\n\n",
               n, lotes, repeticoes_por_lote);

        volatile int resultado = 0;
        for (int lote = 1; lote <= lotes; lote++) {
            struct timespec inicio, fim;
            clock_gettime(CLOCK_MONOTONIC, &inicio);

            for (int r = 0; r < repeticoes_por_lote; r++) {
                resultado = calcular_fibonacci(n);
            }

            clock_gettime(CLOCK_MONOTONIC, &fim);
            double tempo_ms = (fim.tv_sec - inicio.tv_sec) * 1000.0 +
                              (fim.tv_nsec - inicio.tv_nsec) / 1000000.0;

            printf("Lote %d: %.3f ms | Fibonacci(%d) = %d\n",
                   lote, tempo_ms, n, resultado);
        }
        return 0;
    }

    // Execução padrão (conforme enunciado da atividade)
    int a = 0, b = 1, c;
    for (int i = 2; i <= n; i++) {
        c = a + b;
        a = b;
        b = c;
    }

    printf("Fibonacci (%d) = %d\n", n, b);
    return 0;
}

