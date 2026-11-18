"""Resolve o exercício de pares e média com orientação a objetos."""


class ListaNumeros:
    """Mantém uma lista de inteiros e reúne operações sobre ela."""

    def __init__(self, numeros: list[int]) -> None:
        self.numeros = numeros

    def obter_pares(self) -> list[int]:
        """Devolve os elementos divisíveis por dois."""
        return [numero for numero in self.numeros if numero % 2 == 0]

    def calcular_media(self) -> float | None:
        """Calcula a média; devolve None quando a lista está vazia."""
        if not self.numeros:
            return None
        return sum(self.numeros) / len(self.numeros)


def main() -> None:
    lista = ListaNumeros([2, 5, 8, 11, 14])
    print(f"Lista: {lista.numeros}")
    print(f"Números pares: {lista.obter_pares()}")
    media = lista.calcular_media()
    print(f"Média: {media if media is not None else 'não definida (lista vazia)'}")


if __name__ == "__main__":
    main()
