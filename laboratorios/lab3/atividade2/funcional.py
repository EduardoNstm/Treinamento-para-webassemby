"""Resolve o exercício de pares e média com operações funcionais."""

from functools import reduce


def calcular_media(numeros: list[int]) -> float | None:
    """Reduz a lista a uma soma e divide pela quantidade de elementos."""
    if not numeros:
        return None
    soma = reduce(lambda acumulado, numero: acumulado + numero, numeros, 0)
    return soma / len(numeros)


def main() -> None:
    numeros = [2, 5, 8, 11, 14]
    pares = list(filter(lambda numero: numero % 2 == 0, numeros))
    media = calcular_media(numeros)

    print(f"Lista: {numeros}")
    print(f"Números pares: {pares}")
    print(f"Média: {media if media is not None else 'não definida (lista vazia)'}")


if __name__ == "__main__":
    main()
