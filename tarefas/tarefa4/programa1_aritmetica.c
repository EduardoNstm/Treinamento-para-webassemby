#include <stdio.h>

/**
 * Função com redundâncias aritméticas intencionais:
 * - x = a + b
 * - y = a + b (subexpressão comum redundante)
 * - z = x - b (inversão da soma: z = a)
 * - w = z + b (re-adição de b: w = a + b)
 * - r = w - b + y (simplificável para 2*a + b)
 */
int calcular(int a, int b) {
    int x = a + b;
    int y = a + b; // cálculo redundante
    int z = x - b;
    int w = z + b;
    int r = w - b + y; // expressão simplificável
    return r;
}

int main() {
    int a = 10;
    int b = 4;
    int resultado = calcular(a, b);
    printf("Resultado: %d\n", resultado);
    return 0;
}
