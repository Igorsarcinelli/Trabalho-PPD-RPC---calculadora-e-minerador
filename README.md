````markdown
# Trabalho PPD – RPC (Calculadora e Minerador)

Projeto desenvolvido para o Laboratório II de Programação Paralela e Distribuída, utilizando arquitetura cliente/servidor com **Python + gRPC**.

---

## 📁 Estrutura do Projeto

```text
Trabalho-PPD-RPC---calculadora-e-minerador/
├── calculadora/
│   ├── calculator.proto
│   ├── calculator_pb2.py
│   ├── calculator_pb2_grpc.py
│   ├── server.py
│   └── client.py
├── minerador/
│   ├── miner.proto
│   ├── miner_pb2.py
│   ├── miner_pb2_grpc.py
│   ├── server.py
│   └── client.py
└── README.md
````
---

## 🧰 Tecnologias Utilizadas

* **Linguagem:** Python 3
* **RPC:** gRPC
* **Descrição de interface:** Protocol Buffers (`.proto`)
* **Ambiente de desenvolvimento:**

  * Windows com **WSL2 + Ubuntu**
* **Bibliotecas Python:**

  * `grpcio`
  * `grpcio-tools`

---

## ⚙️ Preparando o Ambiente (Linux / WSL)

No terminal (Ubuntu / WSL):

```bash
# Clonar o repositório
git clone https://github.com/Igorsarcinelli/Trabalho-PPD-RPC---calculadora-e-minerador.git
cd Trabalho-PPD-RPC---calculadora-e-minerador

# Criar e ativar o ambiente virtual
python3 -m venv venv
source venv/bin/activate

# Instalar dependências
pip install grpcio grpcio-tools
```

Sempre que abrir um novo terminal:

```bash
cd Trabalho-PPD-RPC---calculadora-e-minerador
source venv/bin/activate
```

---

## 🧮 Executando a Calculadora RPC (Atividade 1)

### Servidor da calculadora

```bash
cd Trabalho-PPD-RPC---calculadora-e-minerador
source venv/bin/activate
cd calculadora
python server.py
```

### Cliente da calculadora

Em outro terminal:

```bash
cd Trabalho-PPD-RPC---calculadora-e-minerador
source venv/bin/activate
cd calculadora
python client.py
```

O cliente mostra um menu com as operações de soma, subtração, multiplicação e divisão, e o servidor registra logs com detalhes das requisições.

---

## ⛏️ Executando o Minerador RPC (Atividade 2)

### Servidor do minerador

```bash
cd Trabalho-PPD-RPC---calculadora-e-minerador
source venv/bin/activate
cd minerador
python server.py
```

O servidor:

* Mantém uma tabela de transações em memória com:

  * `TransactionID`, `Challenge`, `Solution`, `Winner`;
* Gera inicialmente a transação `ID = 0` com `Challenge` aleatório em `[1..20]`;
* Usa a função de hashing **SHA-1** para validar soluções, associando a dificuldade ao valor de `Challenge`;
* Cria uma nova transação automaticamente após aceitar uma solução válida.

### Cliente do minerador

Em outro terminal:

```bash
cd Trabalho-PPD-RPC---calculadora-e-minerador
source venv/bin/activate
cd minerador
python client.py
```

O cliente mostra o menu:

```text
1 - GetTransactionID
2 - GetChallenge
3 - GetTransactionStatus
4 - GetWinner
5 - GetSolution
6 - Mine (minerar)
0 - Sair
```

A opção **Mine** executa todo o fluxo:

1. Obtém o `TransactionID` atual;
2. Busca o `Challenge` correspondente;
3. Realiza a mineração local via força bruta (Proof-of-Work usando SHA-1);
4. Exibe a solução encontrada e o hash;
5. Envia a solução ao servidor via `submitChallenge`;
6. Interpreta o código de retorno (aceita, inválida, já solucionada, ID inválida).

```
