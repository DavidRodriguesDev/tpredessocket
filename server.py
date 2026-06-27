"""
Servidor - Sistema de Matchmaking
==================================

Disciplina: Redes de Computadores II
Trabalho Prático III

Este servidor recebe solicitações de jogadores via socket TCP, organiza-os
em filas de espera por jogo e cria partidas automaticamente quando o número
mínimo de jogadores necessário para aquele jogo é atingido.

Protocolo de comunicação (texto, separado por '|'):
    Cliente -> Servidor : "AGUARDAR" | "STATUS"
    Se AGUARDAR : "AGUARDAR|<nome>|<nivel>|<jogo>"
    Se STATUS   : "STATUS|<nome>|<jogo>"

    Servidor -> Cliente : texto simples com o resultado da operação.

O servidor atende UM cliente por vez (sem threads), conforme exigido
no enunciado do trabalho.
"""

import socket

# ----------------------------------------------------------------------------
# Configurações gerais do servidor
# ----------------------------------------------------------------------------

HOST = "127.0.0.1"   # Endereço onde o servidor vai escutar (localhost)
PORTA = 5050          # Porta utilizada para a comunicação
TAMANHO_BUFFER = 1024  # Tamanho máximo (em bytes) de cada mensagem recebida

# Quantidade mínima de jogadores necessária para formar uma partida em cada jogo.
# O trabalho permite acrescentar mais jogos além dos exemplos do enunciado.
JOGADORES_NECESSARIOS = {
    "valorant": 4,
    "league of legends": 5,
    "counter-strike": 4,
    "fifa": 2,
    "minecraft": 3,
    "rocket league": 3,
    "overwatch": 5,
}

# Estruturas de dados em memória do servidor
# filas_de_espera: dicionário onde a chave é o nome do jogo (em minúsculas)
#                  e o valor é uma lista de jogadores aguardando.
#                  Cada jogador é representado por um dicionário {"nome": ..., "nivel": ...}
filas_de_espera = {}

# historico_de_partidas: lista com todas as partidas já criadas, para fins de
#                         consulta/registro (não é exigido, mas é útil para o relatório).
historico_de_partidas = []

# Contador usado para gerar o identificador (ID) de cada nova partida.
proximo_id_partida = 1


# ----------------------------------------------------------------------------
# Funções auxiliares
# ----------------------------------------------------------------------------

def obter_fila(nome_jogo):
    """
    Retorna a fila de espera referente a um jogo. Caso o jogo ainda não
    possua uma fila criada, uma nova fila vazia é criada automaticamente.
    """
    chave = nome_jogo.lower().strip()
    if chave not in filas_de_espera:
        filas_de_espera[chave] = []
    return filas_de_espera[chave]


def jogadores_minimos(nome_jogo):
    """
    Retorna a quantidade mínima de jogadores necessária para formar uma
    partida do jogo informado. Se o jogo não estiver na tabela conhecida,
    assume-se um valor padrão de 2 jogadores.
    """
    chave = nome_jogo.lower().strip()
    return JOGADORES_NECESSARIOS.get(chave, 2)


def adicionar_jogador_na_fila(nome, nivel, nome_jogo):
    """
    Adiciona um novo jogador na fila do jogo desejado e verifica, em
    seguida, se já existem jogadores suficientes para formar uma partida.

    Retorna uma string com a mensagem de resposta que deve ser enviada
    ao cliente.
    """
    fila = obter_fila(nome_jogo)

    novo_jogador = {"nome": nome, "nivel": nivel}
    fila.append(novo_jogador)

    print(f"[FILA] {nome} (nivel {nivel}) entrou na fila de {nome_jogo}.")
    print(f"[FILA] Fila atual de {nome_jogo}: {[j['nome'] for j in fila]}")

    # Verifica se a fila já atingiu o número mínimo de jogadores
    minimo = jogadores_minimos(nome_jogo)
    if len(fila) >= minimo:
        return criar_partida(nome_jogo, fila, minimo)

    # Caso ainda não haja jogadores suficientes, apenas confirma a entrada na fila
    posicao = len(fila)
    resposta = (
        "Você foi adicionado à fila de espera.\n"
        f"Jogo: {nome_jogo}\n"
        f"Sua posição na fila: {posicao}\n"
        f"Jogadores na fila: {posicao}/{minimo}"
    )
    return resposta


def criar_partida(nome_jogo, fila, minimo):
    """
    Remove da fila a quantidade necessária de jogadores (os primeiros que
    entraram) e cria uma nova partida com um ID único.

    Retorna a mensagem de resposta informando que a partida foi criada.
    """
    global proximo_id_partida

    # Remove os 'minimo' primeiros jogadores da fila (ordem de chegada)
    participantes = [fila.pop(0) for _ in range(minimo)]

    id_partida = proximo_id_partida
    proximo_id_partida += 1

    partida = {
        "id": id_partida,
        "jogo": nome_jogo,
        "participantes": participantes,
    }
    historico_de_partidas.append(partida)

    nomes_participantes = "\n".join(f"  - {p['nome']} (nível {p['nivel']})" for p in participantes)

    print(f"[PARTIDA] Nova partida criada! ID: {id_partida} | Jogo: {nome_jogo}")
    print(f"[PARTIDA] Participantes: {[p['nome'] for p in participantes]}")

    resposta = (
        "Uma nova partida foi criada!\n"
        f"Jogo: {nome_jogo}\n"
        f"ID da partida: {id_partida}\n"
        f"{minimo} jogadores foram selecionados:\n"
        f"{nomes_participantes}"
    )
    return resposta


def consultar_status(nome, nome_jogo):
    """
    Consulta a posição de um jogador específico na fila de um jogo, sem
    adicioná-lo novamente. Usado para a funcionalidade de "consulta da
    posição na fila" pedida no relatório técnico.
    """
    fila = obter_fila(nome_jogo)
    minimo = jogadores_minimos(nome_jogo)

    posicao = None
    for indice, jogador in enumerate(fila, start=1):
        if jogador["nome"].lower() == nome.lower():
            posicao = indice
            break

    if posicao is None:
        return (
            f"O jogador '{nome}' não foi encontrado na fila de {nome_jogo}.\n"
            f"Jogadores na fila: {len(fila)}/{minimo}"
        )

    return (
        f"Jogador: {nome}\n"
        f"Jogo: {nome_jogo}\n"
        f"Posição na fila: {posicao}\n"
        f"Jogadores na fila: {len(fila)}/{minimo}"
    )


def processar_solicitacao(mensagem):
    """
    Interpreta a mensagem recebida do cliente e decide qual ação executar:
    adicionar o jogador a uma fila (AGUARDAR) ou apenas consultar a posição
    atual na fila (STATUS).

    Formato esperado:
        "AGUARDAR|<nome>|<nivel>|<jogo>"
        "STATUS|<nome>|<jogo>"
    """
    partes = mensagem.split("|")
    comando = partes[0].strip().upper()

    if comando == "AGUARDAR" and len(partes) == 4:
        _, nome, nivel_texto, nome_jogo = partes
        try:
            nivel = int(nivel_texto)
        except ValueError:
            return "Erro: o nível informado não é um número válido."
        return adicionar_jogador_na_fila(nome.strip(), nivel, nome_jogo.strip())

    elif comando == "STATUS" and len(partes) == 3:
        _, nome, nome_jogo = partes
        return consultar_status(nome.strip(), nome_jogo.strip())

    else:
        return "Erro: solicitação em formato inválido."


# ----------------------------------------------------------------------------
# Função principal do servidor
# ----------------------------------------------------------------------------

def iniciar_servidor():
    """
    Cria o socket do servidor, faz o bind na porta configurada e entra em
    loop infinito aguardando conexões. Cada cliente é atendido de forma
    sequencial: o servidor aceita a conexão, recebe os dados, processa,
    responde e volta a aguardar uma nova conexão.
    """
    # AF_INET    -> usa endereços IPv4
    # SOCK_STREAM -> usa o protocolo TCP (conexão confiável)
    socket_servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # Permite reutilizar o endereço/porta imediatamente após o servidor
    # ser encerrado (evita erro "Address already in use" em testes seguidos).
    socket_servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    socket_servidor.bind((HOST, PORTA))
    socket_servidor.listen(1)  # fila de conexões pendentes (atendimento sequencial)

    print("=" * 60)
    print("Servidor de Matchmaking iniciado.")
    print(f"Escutando em {HOST}:{PORTA}")
    print("Aguardando conexões de jogadores... (Ctrl+C para encerrar)")
    print("=" * 60)

    try:
        while True:
            # Bloqueia até que um cliente se conecte
            socket_cliente, endereco_cliente = socket_servidor.accept()
            print(f"\n[CONEXÃO] Cliente conectado: {endereco_cliente}")

            try:
                dados_recebidos = socket_cliente.recv(TAMANHO_BUFFER)
                mensagem = dados_recebidos.decode("utf-8")
                print(f"[RECEBIDO] {mensagem}")

                resposta = processar_solicitacao(mensagem)

                socket_cliente.sendall(resposta.encode("utf-8"))
                print(f"[ENVIADO] Resposta enviada ao cliente {endereco_cliente}")

            finally:
                # Fecha a conexão com este cliente antes de aguardar o próximo
                socket_cliente.close()
                print(f"[CONEXÃO] Conexão com {endereco_cliente} encerrada.")

    except KeyboardInterrupt:
        print("\nServidor encerrado pelo usuário (Ctrl+C).")
    finally:
        socket_servidor.close()


if __name__ == "__main__":
    iniciar_servidor()