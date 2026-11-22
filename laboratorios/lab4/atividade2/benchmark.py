#!/usr/bin/env python3
"""
Automação do Microbenchmark JIT vs. AOT
Disciplina: Linguagem de Programação - Jala University
Autor: Eduardo Nascimento do Monte

Realiza duas dimensões de análise comparativa:
  Dimensão 1: Tempo de Inicialização e Execução Única (via time do SO)
  Dimensão 2: Execução Sob Carga e Aquecimento Dinâmico (Warmup / JIT C1/C2 vs AOT O2)
"""

import os
import subprocess
import time
from pathlib import Path


def run_command_capture(cmd: list[str], cwd: Path) -> tuple[str, float]:
    """Executa um comando e mede o tempo de parede (wall-clock time) em milissegundos."""
    start = time.perf_counter()
    proc = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    end = time.perf_counter()
    elapsed_ms = (end - start) * 1000.0
    return proc.stdout.strip(), elapsed_ms


def main() -> None:
    cwd = Path(__file__).resolve().parent
    evidencias_dir = cwd / "evidencias"
    evidencias_dir.mkdir(parents=True, exist_ok=True)

    print("=========================================================")
    print("      MICROBENCHMARK: COMPILAÇÃO JIT vs. AOT             ")
    print("=========================================================")

    # 1. Compilação
    print("\n[Etapa 1/4] Compilando códigos-fonte...")
    subprocess.run(["gcc", "-O2", "fibonacci.c", "-o", "fibonacci"], cwd=cwd, check=True)
    print(" - C (AOT): 'gcc -O2 fibonacci.c -o fibonacci' -> Sucesso")
    subprocess.run(["javac", "Fibonacci.java"], cwd=cwd, check=True)
    print(" - Java (JIT bytecode): 'javac Fibonacci.java' -> Sucesso")

    # 2. Dimensão 1: Tempo de Inicialização e Execução Simples (5 repetições)
    print("\n[Etapa 2/4] Executando Dimensão 1: Inicialização e Execução Rápida (5 rodadas)...")
    rodadas = 5
    tempos_c = []
    tempos_java = []

    for r in range(1, rodadas + 1):
        _, t_c = run_command_capture(["./fibonacci"], cwd)
        _, t_java = run_command_capture(["java", "Fibonacci"], cwd)
        tempos_c.append(t_c)
        tempos_java.append(t_java)
        print(f"  Rodada {r}: C = {t_c:.2f} ms | Java = {t_java:.2f} ms")

    media_c = sum(tempos_c) / len(tempos_c)
    media_java = sum(tempos_java) / len(tempos_java)

    print(f"\n Médias Dimensão 1:")
    print(f"  - C (AOT) : {media_c:.2f} ms")
    print(f"  - Java (JIT/JVM): {media_java:.2f} ms")

    # 3. Dimensão 2: Execução Sob Carga e Aquecimento do JIT (--benchmark)
    print("\n[Etapa 3/4] Executando Dimensão 2: Carga e Aquecimento do JIT (5 lotes de 5M iterações)...")
    out_c_bench, _ = run_command_capture(["./fibonacci", "--benchmark", "5"], cwd)
    out_java_bench, _ = run_command_capture(["java", "Fibonacci", "--benchmark", "5"], cwd)

    print("\n--- Resultado C (AOT) Carga ---")
    print(out_c_bench)
    print("\n--- Resultado Java (JIT) Carga ---")
    print(out_java_bench)

    # 4. Gravação de Evidências em Arquivo
    print("\n[Etapa 4/4] Gravando arquivos de evidências...")

    # Salva saídas das execuções padrão
    out_c_std, _ = run_command_capture(["./fibonacci"], cwd)
    out_java_std, _ = run_command_capture(["java", "Fibonacci"], cwd)

    (evidencias_dir / "saida-c.txt").write_text(
        f"$ time ./fibonacci\n{out_c_std}\n\n"
        f"Tempo médio (5 rodadas): {media_c:.2f} ms\n"
        f"Tempos observados: {[round(t, 2) for t in tempos_c]} ms\n",
        encoding="utf-8"
    )

    (evidencias_dir / "saida-java.txt").write_text(
        f"$ time java Fibonacci\n{out_java_std}\n\n"
        f"Tempo médio (5 rodadas): {media_java:.2f} ms\n"
        f"Tempos observados: {[round(t, 2) for t in tempos_java]} ms\n",
        encoding="utf-8"
    )

    # Relatório resumido do benchmark em texto
    relatorio_txt = []
    relatorio_txt.append("===============================================================================")
    relatorio_txt.append("RELATÓRIO DO MICROBENCHMARK: JIT (Java JVM) vs. AOT (C GCC)")
    relatorio_txt.append("===============================================================================\n")
    relatorio_txt.append("1. DIMENSÃO 1: TEMPO TOTAL DE INICIALIZAÇÃO + EXECUÇÃO (CLI ÚNICO)")
    relatorio_txt.append("-------------------------------------------------------------------------------")
    relatorio_txt.append(f"{'Linguagem':<10} | {'Abordagem':<12} | {'Rodadas (ms)':<35} | {'Média (ms)':<10}")
    relatorio_txt.append("-------------------------------------------------------------------------------")
    tempos_c_str = ", ".join(f"{t:.1f}" for t in tempos_c)
    tempos_java_str = ", ".join(f"{t:.1f}" for t in tempos_java)
    relatorio_txt.append(f"{'C (GCC)':<10} | {'AOT':<12} | {tempos_c_str:<35} | {media_c:.2f}")
    relatorio_txt.append(f"{'Java':<10} | {'JIT':<12} | {tempos_java_str:<35} | {media_java:.2f}")
    relatorio_txt.append("-------------------------------------------------------------------------------\n")
    relatorio_txt.append("2. DIMENSÃO 2: CARGA COMPUTACIONAL E AQUECIMENTO (5 LOTES DE 5.000.000 ITERAÇÕES)")
    relatorio_txt.append("-------------------------------------------------------------------------------")
    relatorio_txt.append("SAÍDA C (AOT):")
    relatorio_txt.append(out_c_bench)
    relatorio_txt.append("\nSAÍDA JAVA (JIT):")
    relatorio_txt.append(out_java_bench)
    relatorio_txt.append("===============================================================================\n")

    relatorio_final = "\n".join(relatorio_txt)
    (evidencias_dir / "benchmark_resultados.txt").write_text(relatorio_final, encoding="utf-8")
    print(f" - Gravado: {evidencias_dir / 'benchmark_resultados.txt'}")
    print(f" - Gravado: {evidencias_dir / 'saida-c.txt'}")
    print(f" - Gravado: {evidencias_dir / 'saida-java.txt'}")


if __name__ == "__main__":
    main()

