import hashlib

import grpc

import miner_pb2
import miner_pb2_grpc


def menu():
    print("\n=== CLIENTE MINERADOR ===")
    print("1 - GetTransactionID")
    print("2 - GetChallenge")
    print("3 - GetTransactionStatus")
    print("4 - GetWinner")
    print("5 - GetSolution")
    print("6 - Mine (minerar)")
    print("0 - Sair")
    return input("Escolha: ")


def mine(stub, client_id: int):
    # 1) Buscar transactionID atual
    tid_resp = stub.GetTransactionID(miner_pb2.Empty())
    tid = tid_resp.transaction_id
    print(f"Transaction atual: {tid}")

    # 2) Buscar challenge
    chal_resp = stub.GetChallenge(
        miner_pb2.TransactionIDRequest(transaction_id=tid)
    )
    if chal_resp.challenge == -1:
        print("ID inválido.")
        return

    challenge = chal_resp.challenge
    print(f"Challenge recebido: {challenge}")

    # 3) Minerar localmente (força bruta simples)
    print("Minerando... (pode levar um tempinho)")
    nonce = 0
    base_prefix = f"client{client_id}-tid{tid}-"

    while True:
        candidate = f"{base_prefix}{nonce}"
        h = hashlib.sha1(candidate.encode("utf-8")).hexdigest()

        first_5_hex = h[:5]
        first_20_bits = int(first_5_hex, 16)

        if first_20_bits < (1 << (20 - challenge)):
            print("✅ Solução encontrada!")
            print("Solution string:", candidate)
            print("SHA-1:", h)
            solution = candidate
            break

        nonce += 1
        if nonce % 100000 == 0:
            print(f"... {nonce} tentativas")

    # 4) Submeter ao servidor
    resp = stub.SubmitChallenge(
        miner_pb2.SubmitRequest(
            transaction_id=tid,
            client_id=client_id,
            solution=solution,
        )
    )

    # 5) Interpretar resposta
    if resp.code == 1:
        print("Servidor: solução aceita, você é o vencedor! 🎉")
    elif resp.code == 0:
        print("Servidor: solução inválida.")
    elif resp.code == 2:
        print("Servidor: esse desafio já foi resolvido.")
    elif resp.code == -1:
        print("Servidor: transactionID inválida.")


def main():
    address = input("Endereço do servidor (ex: localhost:50052): ").strip()
    if not address:
        address = "localhost:50052"

    client_id = int(input("Digite seu ClientID (ex: 1): "))

    channel = grpc.insecure_channel(address)
    stub = miner_pb2_grpc.MinerStub(channel)

    while True:
        opcao = menu()

        if opcao == "0":
            print("Saindo...")
            break

        elif opcao == "1":
            resp = stub.GetTransactionID(miner_pb2.Empty())
            print("TransactionID atual:", resp.transaction_id)

        elif opcao == "2":
            tid = int(input("TransactionID: "))
            resp = stub.GetChallenge(
                miner_pb2.TransactionIDRequest(transaction_id=tid)
            )
            print("Challenge:", resp.challenge)

        elif opcao == "3":
            tid = int(input("TransactionID: "))
            resp = stub.GetTransactionStatus(
                miner_pb2.TransactionIDRequest(transaction_id=tid)
            )
            print("Status (0 resolvido, 1 pendente, -1 inválido):", resp.status)

        elif opcao == "4":
            tid = int(input("TransactionID: "))
            resp = stub.GetWinner(
                miner_pb2.TransactionIDRequest(transaction_id=tid)
            )
            print(
                "Winner ClientID (0 = ninguém ainda, -1 inválido):",
                resp.winner_client_id,
            )

        elif opcao == "5":
            tid = int(input("TransactionID: "))
            resp = stub.GetSolution(
                miner_pb2.TransactionIDRequest(transaction_id=tid)
            )
            print("Status:", resp.status)
            print("Challenge:", resp.challenge)
            print("Solution:", resp.solution)

        elif opcao == "6":
            mine(stub, client_id)

        else:
            print("Opção inválida.")


if __name__ == "__main__":
    main()
