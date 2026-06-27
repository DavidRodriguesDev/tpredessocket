"""
Cliente - Jogador
=================

Disciplina: Redes de Computadores II
Trabalho Prático III

Este programa representa um jogador que deseja participar de uma partida
online. Ele coleta o nome, o nível e o jogo desejado, envia essas
informações ao servidor de matchmaking e exibe a resposta recebida.

O cliente também oferece a opção de apenas consultar a posição atual na
fila (sem entrar novamente nela), o que é útil para demonstrar a
funcionalidade de "consulta da posição na fila" pedida no relatório técnico.
"""

import socket

# ----------------------------------------------------------------------------
# Configurações de conexão (devem ser as mesmas usadas pelo servidor)
# ----------------------------------------------------------------------------

HOST = "127.0.0.1"   # Endereço do servidor
PORTA = 5050          # Porta do servidor
TAMANHO_BUFFER = 1024  # Tamanho máximo (em bytes) da resposta recebida

# Lista de jogos sugeridos apenas para orientar o usuário (não é uma lista
# fechada: o usuário pode digitar qualquer nome de jogo).
JOGOS_SUGERIDOS = [
    "Valorant",
    "League of Legends",
    "Counter-Strike",
    "FIFA",
    "Minecraft",
    "Rocket League",
    "Overwatch",
]


def ler_nivel():
    """
    Solicita ao usuário o nível do jogador, garantindo que o valor digitado
    seja um número inteiro entre 1 e 100.
    """
    while True:
        valor_digitado = input("Nível do jogador (1 a 100): ").strip()
        try:
            nivel = int(valor_digitado)
        except ValueError:
            print("Por favor, digite um número inteiro válido.\n")
            continue

        if 1 <= nivel <= 100:
            return nivel

        print("O nível deve estar entre 1 e 100. Tente novamente.\n")


def coletar_dados_jogador():
    """
    Coleta as informações do jogador: nome, nível e jogo desejado.
    Retorna uma tupla (nome, nivel, jogo).
    """
    print("\nJogos sugeridos:", ", ".join(JOGOS_SUGERIDOS))

    nome = input("Nome do jogador: ").strip()
    while nome == "":
        nome = input("O nome não pode ser vazio. Nome do jogador: ").strip()

    nivel = ler_nivel()

    jogo = input("Jogo desejado: ").strip()
    while jogo == "":
        jogo = input("O jogo não pode ser vazio. Jogo desejado: ").strip()

    return nome, nivel, jogo


def enviar_mensagem(mensagem):
    """
    Abre uma conexão com o servidor, envia a mensagem informada e retorna
    a resposta recebida como texto. A conexão é encerrada automaticamente
    ao final, mesmo se ocorrer algum erro.
    """
    # Cria um socket TCP/IPv4 novo para cada solicitação, simulando o
    # comportamento de um cliente que se conecta, envia uma solicitação
    # e recebe uma resposta.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as socket_cliente:
        socket_cliente.connect((HOST, PORTA))
        socket_cliente.sendall(mensagem.encode("utf-8"))

        dados_recebidos = socket_cliente.recv(TAMANHO_BUFFER)
        resposta = dados_recebidos.decode("utf-8")

    return resposta


def solicitar_entrada_na_fila():
    """
    Fluxo principal: coleta os dados do jogador, monta a mensagem
    "AGUARDAR" e envia ao servidor para entrar na fila do jogo escolhido.
    """
    nome, nivel, jogo = coletar_dados_jogador()

    mensagem = f"AGUARDAR|{nome}|{nivel}|{jogo}"

    try:
        resposta = enviar_mensagem(mensagem)
    except ConnectionRefusedError:
        print("\nNão foi possível conectar ao servidor. Verifique se ele está em execução.")
        return

    print("\n----- Resposta do servidor -----")
    print(resposta)
    print("---------------------------------\n")


def consultar_posicao_na_fila():
    """
    Permite ao jogador consultar sua posição atual em uma fila, sem
    precisar entrar nela novamente.
    """
    nome = input("Nome do jogador: ").strip()
    jogo = input("Jogo: ").strip()

    mensagem = f"STATUS|{nome}|{jogo}"

    try:
        resposta = enviar_mensagem(mensagem)
    except ConnectionRefusedError:
        print("\nNão foi possível conectar ao servidor. Verifique se ele está em execução.")
        return

    print("\n----- Resposta do servidor -----")
    print(resposta)
    print("---------------------------------\n")


def exibir_menu():
    """Exibe o menu principal de opções do cliente."""
    print("=" * 60)
    print("  CLIENTE - SISTEMA DE MATCHMAKING")
    print("=" * 60)
    print("1 - Entrar na fila de um jogo")
    print("2 - Consultar minha posição na fila")
    print("3 - Sair")


def main():
    """Loop principal do cliente, exibindo o menu até o usuário decidir sair."""
    while True:
        exibir_menu()
        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            solicitar_entrada_na_fila()
        elif opcao == "2":
            consultar_posicao_na_fila()
        elif opcao == "3":
            print("Encerrando o cliente. Até logo!")
            break
        else:
            print("Opção inválida. Tente novamente.\n")


if __name__ == "__main__":
    main()