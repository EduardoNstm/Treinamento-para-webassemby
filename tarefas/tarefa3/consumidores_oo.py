"""
Registro de Consumidores — Abordagem Orientada a Objetos
Disciplina: Linguagem de Programação - Jala University
Autor: Eduardo Nascimento do Monte

Nesta abordagem, dados e comportamentos são encapsulados em entidades coesas:
a classe Consumidor modela o indivíduo e suas propriedades, enquanto a classe
CadastroConsumidores gerencia a coleção e as operações do domínio de negócio.
"""

from typing import List


class Consumidor:
    """
    Representa a entidade de um consumidor.
    Encapsula o estado (nome, endereço, cidade) e comportamentos relacionados.
    """

    def __init__(self, nome: str, endereco: str, cidade: str) -> None:
        self._nome: str = nome.strip()
        self._endereco: str = endereco.strip()
        self._cidade: str = cidade.strip()

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def endereco(self) -> str:
        return self._endereco

    @property
    def cidade(self) -> str:
        return self._cidade

    def reside_em(self, cidade: str) -> bool:
        """Verifica se o consumidor reside na cidade indicada (sem distinção de maiúsculas/minúsculas)."""
        return self._cidade.lower() == cidade.strip().lower()

    def formatar_dados(self) -> str:
        """Retorna uma representação legível e padronizada dos dados do consumidor."""
        return f"- Nome: {self._nome} | Endereço: {self._endereco} | Cidade: {self._cidade}"

    def __repr__(self) -> str:
        return f"Consumidor(nome='{self._nome}', cidade='{self._cidade}')"

    def __str__(self) -> str:
        return self.formatar_dados()


class CadastroConsumidores:
    """
    Gerencia a coleção de consumidores registrados.
    Encapsula a coleção em memória e provê operações de negócio sobre ela.
    """

    def __init__(self) -> None:
        self._consumidores: List[Consumidor] = []

    def registrar(self, consumidor: Consumidor) -> None:
        """Adiciona um novo consumidor ao cadastro."""
        if not isinstance(consumidor, Consumidor):
            raise TypeError("O objeto a ser registrado deve ser uma instância de Consumidor.")
        self._consumidores.append(consumidor)

    def total(self) -> int:
        """Retorna a quantidade total de consumidores registrados."""
        return len(self._consumidores)

    def listar_todos(self) -> None:
        """Exibe todos os consumidores cadastrados."""
        if not self._consumidores:
            print("Nenhum consumidor registrado.")
            return

        print(f"Total de consumidores registrados: {self.total()}")
        for consumidor in self._consumidores:
            print(consumidor.formatar_dados())

    def buscar_por_cidade(self, cidade: str) -> List[Consumidor]:
        """Localiza e retorna uma lista com os consumidores que residem na cidade informada."""
        return [c for c in self._consumidores if c.reside_em(cidade)]


def main() -> None:
    print("==================================================")
    print("  CADASTRO DE CONSUMIDORES — ORIENTAÇÃO A OBJETOS ")
    print("==================================================")

    # Instancia o gerenciador de cadastro
    cadastro = CadastroConsumidores()

    # 1. Registrar novos consumidores
    print("\n--- 1. Registrando Consumidores ---")
    c1 = Consumidor("Ana Silva", "Rua das Flores, 120", "São Paulo")
    c2 = Consumidor("Carlos Oliveira", "Av. Central, 450", "Belo Horizonte")
    c3 = Consumidor("Beatriz Costa", "Rua Bahia, 88", "São Paulo")
    c4 = Consumidor("Daniel Santos", "Praça da Sé, 10", "Rio de Janeiro")

    cadastro.registrar(c1)
    cadastro.registrar(c2)
    cadastro.registrar(c3)
    cadastro.registrar(c4)

    print(f"{cadastro.total()} consumidores registrados com sucesso.")

    # 2. Exibir todos os consumidores registrados
    print("\n--- 2. Listagem de Todos os Consumidores ---")
    cadastro.listar_todos()

    # 3. Buscar consumidores por cidade
    cidade_alvo = "São Paulo"
    print(f"\n--- 3. Busca de Consumidores na Cidade '{cidade_alvo}' ---")
    encontrados = cadastro.buscar_por_cidade(cidade_alvo)

    if encontrados:
        print(f"Encontrado(s) {len(encontrados)} consumidor(es) em {cidade_alvo}:")
        for c in encontrados:
            print(c.formatar_dados())
    else:
        print(f"Nenhum consumidor encontrado na cidade {cidade_alvo}.")

    print("==================================================")


if __name__ == "__main__":
    main()

