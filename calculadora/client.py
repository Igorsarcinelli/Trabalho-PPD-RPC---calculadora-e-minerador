import grpc

import calculator_pb2
import calculator_pb2_grpc


def ler_operandos():
    a = float(input("Digite o primeiro número: "))
    b = float(input("Digite o segundo número: "))
    return a, b


def main():
    # se cliente e servidor estiverem na mesma máquina:
    channel = grpc.insecure_channel("localhost:50051")
    stub = calculator_pb2_grpc.CalculatorStub(channel)

    while True:
        print("\n=== CALCULADORA RPC ===")
        print("1 - Soma")
        print("2 - Subtração")
        print("3 - Multiplicação")
        print("4 - Divisão")
        print("0 - Sair")

        opcao = input("Escolha: ")

        if opcao == "0":
            print("Saindo...")
            break

        if opcao not in {"1", "2", "3", "4"}:
            print("Opção inválida.")
            continue

        a, b = ler_operandos()
        req = calculator_pb2.BinaryOp(a=a, b=b)

        if opcao == "1":
            resp = stub.Add(req)
        elif opcao == "2":
            resp = stub.Sub(req)
        elif opcao == "3":
            resp = stub.Mul(req)
        else:  # "4"
            resp = stub.Div(req)

        if resp.error:
            print("Erro:", resp.error)
        else:
            print("Resultado:", resp.result)


if __name__ == "__main__":
    main()
