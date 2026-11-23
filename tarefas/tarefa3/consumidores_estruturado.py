"""
Registro de Consumidores — Abordagem Estruturada
Disciplina: Linguagem de Programação - Jala University
Autor: Eduardo Nascimento do Monte

Nesta abordagem, os dados são armazenados em estruturas simples (dicionários e listas)
e o comportamento é definido por meio de funções isoladas que manipulam essas estruturas.
"""


def criar_consumidor(nome: str, endereco: str, cidade: str) -> dict:
    """Cria e retorna uma estrutura simples (dicionário) com os dados do consumidor."""
    return {
        "nome": nome,
        "endereco": endereco,
        "cidade": cidade
    }


def registrar_consumidor(lista_consumidores: list, consumidor: dict) -> None:
    """Adiciona um registro de consumidor à lista global ou repassada."""
    lista_consumidores.append(consumidor)


def formatar_consumidor(consumidor: dict) -> str:
    """Retorna uma representação textual formatada de um consumidor."""
    return f"- Nome: {consumidor['nome']} | Endereço: {consumidor['endereco']} | Cidade: {consumidor['cidade']}"


def exibir_consumidores(lista_consumidores: list) -> None:
    """Exibe todos os consumidores registrados no sistema."""
    if not lista_consumidores:
        print("Nenhum consumidor registrado.")
        return

    print(f"Total de consumidores registrados: {len(lista_consumidores)}")
    for c in lista_consumidores:
        print(formatar_consumidor(c))


def buscar_consumidores_por_cidade(lista_consumidores: list, cidade_busca: str) -> list:
    """Filtra e retorna os consumidores que pertencem à cidade informada (sem case sensitivity)."""
    resultado = []
    cidade_normalizada = cidade_busca.strip().lower()
    for c in lista_consumidores:
        if c["cidade"].strip().lower() == cidade_normalizada:
            resultado.append(c)
    return resultado


def main() -> None:
    print("==================================================")
    print("  CADASTRO DE CONSUMIDORES — PARADIGMA ESTRUTURADO")
    print("==================================================")

    # Base de dados em memória: lista de dicionários
    banco_consumidores = []

    # 1. Registrar novos consumidores
    print("\n--- 1. Registrando Consumidores ---")
    c1 = criar_consumidor("Ana Silva", "Rua das Flores, 120", "São Paulo")
    c2 = criar_consumidor("Carlos Oliveira", "Av. Central, 450", "Belo Horizonte")
    c3 = criar_consumidor("Beatriz Costa", "Rua Bahia, 88", "São Paulo")
    c4 = criar_consumidor("Daniel Santos", "Praça da Sé, 10", "Rio de Janeiro")

    registrar_consumidor(banco_consumidores, c1)
    registrar_consumidor(banco_consumidores, c2)
    registrar_consumidor(banco_consumidores, c3)
    registrar_consumidor(banco_consumidores, c4)

    print("4 consumidores registrados com sucesso.")

    # 2. Exibir todos os consumidores registrados
    print("\n--- 2. Listagem de Todos os Consumidores ---")
    exibir_consumidores(banco_consumidores)

    # 3. Buscar consumidores por cidade
    cidade_alvo = "São Paulo"
    print(f"\n--- 3. Busca de Consumidores na Cidade '{cidade_alvo}' ---")
    encontrados = buscar_consumidores_por_cidade(banco_consumidores, cidade_alvo)

    if encontrados:
        print(f"Encontrado(s) {len(encontrados)} consumidor(es) em {cidade_alvo}:")
        for c in encontrados:
            print(formatar_consumidor(c))
    else:
        print(f"Nenhum consumidor encontrado na cidade {cidade_alvo}.")

    print("==================================================")


if __name__ == "__main__":
    main()

