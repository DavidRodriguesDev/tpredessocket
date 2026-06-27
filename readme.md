# Sistema de Matchmaking — Cliente/Servidor com Sockets

Trabalho Prático III — Redes de Computadores II (BSI)

Aplicação cliente-servidor em Python, usando a biblioteca `socket` (TCP),
que simula um sistema de matchmaking de jogos online: jogadores entram em
filas de espera por jogo e o servidor cria partidas automaticamente quando
o número mínimo de jogadores para aquele jogo é atingido.

## Estrutura do projeto

```
matchmaking/
├── server.py   # Servidor: gerencia filas e cria as partidas
├── client.py   # Cliente: coleta dados do jogador e fala com o servidor
└── README.md
```

## Requisitos

- Python 3.8 ou superior
- Nenhuma biblioteca externa é necessária — o projeto usa apenas a
  biblioteca padrão (`socket`), conforme exigido pelo enunciado.

## Como rodar

O servidor precisa estar em execução **antes** de qualquer cliente se conectar.

### 1. Inicie o servidor

```bash
python server.py
```

Você verá uma mensagem indicando que o servidor está escutando em
`127.0.0.1:5050` e aguardando conexões.

### 2. Inicie um (ou mais) clientes

Em outro terminal:

```bash
python client.py
```

O cliente exibe um menu com três opções:

```
1 - Entrar na fila de um jogo
2 - Consultar minha posição na fila
3 - Sair
```

Escolhendo a opção 1, o programa pede:

- Nome do jogador
- Nível do jogador (1 a 100, com validação)
- Jogo desejado (pode ser qualquer nome; não precisa ser um dos exemplos)

Depois de enviar os dados, o cliente exibe a resposta do servidor:
ou a confirmação de entrada na fila, ou o aviso de que uma nova partida
foi criada (com o ID da partida e a lista de participantes).

A opção 2 permite consultar a posição atual de um jogador em uma fila,
sem inseri-lo novamente.

> Como o servidor atende um cliente por vez, para simular vários
> jogadores entrando na fila basta executar `client.py` várias vezes
> (em terminais separados ou sequencialmente), preenchendo nomes
> diferentes a cada execução.

## Como o sistema funciona

### Filas por jogo

O servidor mantém, em memória, um dicionário onde cada chave é o nome de
um jogo e o valor é a lista de jogadores aguardando aquele jogo. As filas
são criadas dinamicamente: o jogador pode digitar qualquer nome de jogo,
não apenas os exemplos do enunciado.

### Jogadores necessários por jogo

| Jogo               | Jogadores necessários |
|---------------------|:---------------------:|
| Valorant             | 4 |
| League of Legends    | 5 |
| Counter-Strike       | 4 |
| FIFA                  | 2 |
| Minecraft             | 3 |
| Rocket League         | 3 |
| Overwatch             | 5 |

Jogos digitados pelo usuário que não estejam nessa tabela usam um valor
padrão de **2 jogadores** por partida (assim o sistema não trava para um
jogo não cadastrado).

### Criação de partidas

Sempre que um novo jogador entra em uma fila, o servidor verifica se a
fila atingiu a quantidade mínima necessária. Se sim:

1. Os jogadores necessários (os que entraram primeiro) são removidos da fila;
2. Uma nova partida é criada com um ID sequencial único;
3. O servidor responde ao último jogador informando o ID da partida e a
   lista de participantes selecionados.

### Protocolo de comunicação

A comunicação entre cliente e servidor usa mensagens de texto simples,
separadas pelo caractere `|`:

```
AGUARDAR|<nome>|<nível>|<jogo>      -> entra na fila do jogo informado
STATUS|<nome>|<jogo>                 -> consulta a posição na fila
```

O servidor responde com um texto descrevendo o resultado da operação
(adicionado à fila, partida criada, jogador não encontrado, erro de
formato, etc.).

## Observações de implementação

- O servidor atende **um cliente por vez** (sem threads), conforme
  permitido/exigido pelo enunciado: ele aceita uma conexão, processa a
  solicitação, envia a resposta, fecha a conexão e volta a aguardar a
  próxima.
- Todo o estado (filas e histórico de partidas) é mantido em memória,
  enquanto o processo do servidor estiver em execução.
- O endereço (`HOST`) e a porta (`PORTA`) usados pelo cliente e pelo
  servidor estão definidos no topo de cada arquivo e podem ser alterados
  se necessário (por exemplo, para rodar cliente e servidor em máquinas
  diferentes na mesma rede, basta trocar `127.0.0.1` pelo IP do servidor).

## Qual interpretador usar no PyCharm

Este projeto não tem nenhuma dependência externa — usa só a biblioteca
padrão do Python (`socket`). Por isso, qualquer uma das opções funciona,
mas a recomendação é:

**Use um `venv` simples.**

Motivo: o projeto não tem nenhuma dependência (não há `requirements.txt`,
não é instalado nenhum pacote), então não há vantagem prática em usar
`conda` (que é mais indicado quando se precisa de pacotes binários
pesados, como os de ciência de dados) ou `uv` (que brilha quando há
várias dependências e se quer resolução/instalação rápida). Para um
trabalho de sockets puro, o `venv` da biblioteca padrão é o suficiente,
mais leve e é exatamente o que o PyCharm já oferece nativamente.

Como configurar no PyCharm:

1. `File > Settings > Project: matchmaking > Python Interpreter`
2. `Add Interpreter > Add Local Interpreter`
3. Selecione **Virtualenv Environment** → **New environment**
4. Escolha a versão do Python instalada (3.8+) e confirme.

Se você já usa o `uv` no dia a dia e prefere manter o padrão, ele também
funciona sem problemas (`uv venv` + selecionar o interpretador gerado em
`.venv` no PyCharm) — a diferença de desempenho simplesmente não importa
aqui, já que não há pacotes para instalar.