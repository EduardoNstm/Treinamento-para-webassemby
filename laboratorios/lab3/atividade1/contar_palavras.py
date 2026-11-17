"""Conta as palavras mais frequentes do texto.txt desta atividade."""

from collections import Counter
from pathlib import Path
import re


def contar_palavras(texto: str) -> Counter[str]:
    """Normaliza o texto e conta palavras, incluindo acentos."""
    palavras = re.findall(r"[^\W\d_]+", texto.casefold(), flags=re.UNICODE)
    return Counter(palavras)


def main() -> None:
    # O caminho baseado neste arquivo permite executar o script de qualquer pasta.
    arquivo = Path(__file__).with_name("texto.txt")
    try:
        texto = arquivo.read_text(encoding="utf-8")
    except OSError as erro:
        raise SystemExit(f"Não foi possível ler {arquivo}: {erro}") from erro

    frequencias = contar_palavras(texto)
    if not frequencias:
        print("O arquivo não contém palavras para contar.")
        return

    # A ordenação alfabética desempata frequências iguais de forma previsível.
    mais_frequentes = sorted(frequencias.items(), key=lambda item: (-item[1], item[0]))[:5]
    print(f"Arquivo analisado: {arquivo.name}")
    print("Cinco palavras mais frequentes:")
    for palavra, quantidade in mais_frequentes:
        print(f"- {palavra}: {quantidade}")


if __name__ == "__main__":
    main()
