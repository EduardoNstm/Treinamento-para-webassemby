/*
 * Atividade #2 - Microbenchmark JIT vs. AOT
 * Versão JIT (Compilação Just-In-Time na JVM com HotSpot)
 * Disciplina: Linguagem de Programação - Jala University
 * Autor: Eduardo Nascimento do Monte
 */

public class Fibonacci {

    /**
     * Executa o cálculo iterativo de Fibonacci para n termos.
     */
    public static int calcularFibonacci(int n) {
        int a = 0, b = 1, c;
        for (int i = 2; i <= n; i++) {
            c = a + b;
            a = b;
            b = c;
        }
        return b;
    }

    public static void main(String[] args) {
        int n = 40;

        // Modo Benchmark sob carga contínua (se solicitado via argumento)
        if (args.length > 0 && args[0].equals("--benchmark")) {
            int repeticoesPorLote = 5000000;
            int lotes = 5;
            if (args.length > 1) {
                lotes = Integer.parseInt(args[1]);
            }

            System.out.println("=== Microbenchmark JIT (Java - JVM HotSpot) ===");
            System.out.println("Calculando Fibonacci(" + n + ") em " + lotes +
                               " lotes de " + repeticoesPorLote + " repeticoes...\n");

            int resultado = 0;
            for (int lote = 1; lote <= lotes; lote++) {
                long inicio = System.nanoTime();

                for (int r = 0; r < repeticoesPorLote; r++) {
                    resultado = calcularFibonacci(n);
                }

                long fim = System.nanoTime();
                double tempoMs = (fim - inicio) / 1_000_000.0;

                System.out.printf("Lote %d: %.3f ms | Fibonacci(%d) = %d%n",
                                  lote, tempoMs, n, resultado);
            }
            return;
        }

        // Execução padrão (conforme enunciado da atividade)
        int a = 0, b = 1, c;
        for (int i = 2; i <= n; i++) {
            c = a + b;
            a = b;
            b = c;
        }

        System.out.println("Fibonacci(" + n + ") = " + b);
    }
}

