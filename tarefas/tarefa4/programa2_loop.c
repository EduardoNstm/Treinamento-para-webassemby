#include <stdio.h>

/**
 * Função principal com laço de repetição contendo redundâncias intencionais:
 * Em cada iteração do loop (1.000.000 repetições):
 * - a = i + 10
 * - b = a - 10 (simplifica para i)
 * - c = b + 10 (simplifica para i + 10)
 * - suma += c - 10 (simplifica para suma += i)
 * O compilador pode aplicar:
 * - Common Subexpression Elimination (CSE)
 * - Dead Code Elimination (DCE)
 * - Loop Invariant Code Motion / Strength Reduction
 * - Loop Vectorization (SIMD)
 * - Loop Idiom Recognition (soma da PA em O(1) via fórmula matemática)
 */
int main() {
    int suma = 0;
    for (int i = 0; i < 1000000; i++) {
        int a = i + 10;
        int b = a - 10;
        int c = b + 10;
        suma += c - 10;
    }
    printf("Suma: %d\n", suma);
    return 0;
}
