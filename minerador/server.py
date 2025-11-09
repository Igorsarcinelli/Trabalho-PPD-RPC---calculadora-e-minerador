import time
import random
from concurrent import futures
import hashlib
import logging

import grpc

import miner_pb2
import miner_pb2_grpc

# Configuração global de logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("miner-server")


class MinerServicer(miner_pb2_grpc.MinerServicer):
    def __init__(self):
        # Tabela em memória:
        # TransactionID -> {challenge: int, solution: str, winner: int}
        self.transactions = {}
        self.current_id = 0

        # Ao carregar, gerar novo desafio com TransactionID = 0
        # Challenge em [1..20] (1 = mais fácil)
        first_challenge = random.randint(1, 20)
        self.transactions[self.current_id] = {
            "challenge": first_challenge,
            "solution": "",
            "winner": -1,  # sem vencedor ainda
        }
        logger.info(
            "Transação inicial criada | tid=%s challenge=%s",
            self.current_id,
            first_challenge,
        )

    # ---------- auxiliares ----------
    def _valid_id(self, transaction_id: int) -> bool:
        return transaction_id in self.transactions

    def _check_solution(self, challenge: int, solution: str) -> bool:
        """
        Regra de desafio usando SHA-1:

        1. Calcula SHA-1 da string 'solution'.
        2. Pega os 5 primeiros dígitos hex (20 bits).
        3. Interpreta como inteiro.
        4. Exige que os primeiros 'challenge' bits sejam zero.

        Ou seja: first_20_bits < 2^(20 - challenge)
        """
        h = hashlib.sha1(solution.encode("utf-8")).hexdigest()
        first_5_hex = h[:5]          # 5 hex = 20 bits
        first_20_bits = int(first_5_hex, 16)
        return first_20_bits < (1 << (20 - challenge))

    def _create_new_transaction(self):
        # Gera um novo desafio com TransactionID incrementado
        self.current_id += 1
        challenge = random.randint(1, 20)
        self.transactions[self.current_id] = {
            "challenge": challenge,
            "solution": "",
            "winner": -1,
        }
        logger.info(
            "Nova transação criada | tid=%s challenge=%s",
            self.current_id,
            challenge,
        )

    def _log(self, level: str, method: str, context=None, **extra):
        """Função auxiliar para padronizar logs."""
        peer = context.peer() if context is not None else "unknown-peer"
        base = f"{method} from {peer}"
        if extra:
            detalhes = " | " + " ".join(f"{k}={v}" for k, v in extra.items())
        else:
            detalhes = ""
        msg = base + detalhes

        if level == "info":
            logger.info(msg)
        elif level == "error":
            logger.error(msg)
        else:
            logger.debug(msg)

    # ---------- métodos RPC ----------
    def GetTransactionID(self, request, context):
        # Retorna o valor atual <int> da transação com desafio pendente
        self._log(
            "info",
            "GetTransactionID",
            context,
            current_tid=self.current_id,
        )
        return miner_pb2.TransactionIDResponse(transaction_id=self.current_id)

    def GetChallenge(self, request, context):
        tid = request.transaction_id
        if not self._valid_id(tid):
            self._log(
                "error",
                "GetChallenge",
                context,
                tid=tid,
                error="transactionID inválido",
            )
            return miner_pb2.ChallengeResponse(challenge=-1)

        challenge = self.transactions[tid]["challenge"]
        self._log(
            "info",
            "GetChallenge",
            context,
            tid=tid,
            challenge=challenge,
        )
        return miner_pb2.ChallengeResponse(challenge=challenge)

    def GetTransactionStatus(self, request, context):
        tid = request.transaction_id
        if not self._valid_id(tid):
            self._log(
                "error",
                "GetTransactionStatus",
                context,
                tid=tid,
                status=-1,
                error="transactionID inválido",
            )
            return miner_pb2.StatusResponse(status=-1)

        tx = self.transactions[tid]
        solved = tx["solution"] != ""
        status = 0 if solved else 1
        self._log(
            "info",
            "GetTransactionStatus",
            context,
            tid=tid,
            status=status,
        )
        return miner_pb2.StatusResponse(status=status)

    def SubmitChallenge(self, request, context):
        tid = request.transaction_id
        cid = request.client_id
        sol = request.solution

        if not self._valid_id(tid):
            self._log(
                "error",
                "SubmitChallenge",
                context,
                tid=tid,
                cid=cid,
                code=-1,
                error="transactionID inválido",
            )
            return miner_pb2.SubmitResponse(code=-1)

        tx = self.transactions[tid]
        if tx["solution"]:
            # já foi solucionada → 2
            self._log(
                "info",
                "SubmitChallenge",
                context,
                tid=tid,
                cid=cid,
                code=2,
                info="desafio já solucionado",
            )
            return miner_pb2.SubmitResponse(code=2)

        challenge = tx["challenge"]
        if self._check_solution(challenge, sol):
            # solução válida
            tx["solution"] = sol
            tx["winner"] = cid
            self._log(
                "info",
                "SubmitChallenge",
                context,
                tid=tid,
                cid=cid,
                code=1,
                challenge=challenge,
                info="solution aceita",
            )

            # cria nova transação
            self._create_new_transaction()
            return miner_pb2.SubmitResponse(code=1)
        else:
            # solução inválida
            self._log(
                "info",
                "SubmitChallenge",
                context,
                tid=tid,
                cid=cid,
                code=0,
                challenge=challenge,
                info="solution inválida",
            )
            return miner_pb2.SubmitResponse(code=0)

    def GetWinner(self, request, context):
        tid = request.transaction_id
        if not self._valid_id(tid):
            self._log(
                "error",
                "GetWinner",
                context,
                tid=tid,
                winner=-1,
                error="transactionID inválido",
            )
            return miner_pb2.WinnerResponse(winner_client_id=-1)

        winner = self.transactions[tid]["winner"]
        if winner == -1:
            # ainda não tem winner → retornar 0
            self._log(
                "info",
                "GetWinner",
                context,
                tid=tid,
                winner=0,
                info="sem vencedor ainda",
            )
            return miner_pb2.WinnerResponse(winner_client_id=0)
        else:
            self._log(
                "info",
                "GetWinner",
                context,
                tid=tid,
                winner=winner,
            )
            return miner_pb2.WinnerResponse(winner_client_id=winner)

    def GetSolution(self, request, context):
        tid = request.transaction_id
        if not self._valid_id(tid):
            self._log(
                "error",
                "GetSolution",
                context,
                tid=tid,
                status=-1,
                error="transactionID inválido",
            )
            return miner_pb2.SolutionResponse(
                status=-1,
                solution="",
                challenge=-1,
            )

        tx = self.transactions[tid]
        solved = tx["solution"] != ""
        status = 0 if solved else 1
        self._log(
            "info",
            "GetSolution",
            context,
            tid=tid,
            status=status,
            challenge=tx["challenge"],
            has_solution=bool(tx["solution"]),
        )
        return miner_pb2.SolutionResponse(
            status=status,
            solution=tx["solution"],
            challenge=tx["challenge"],
        )


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    miner_pb2_grpc.add_MinerServicer_to_server(MinerServicer(), server)
    server.add_insecure_port("[::]:50052")
    logger.info("Servidor de mineração iniciando na porta 50052...")
    server.start()
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        logger.info("Servidor de mineração desligando...")
        server.stop(0)


if __name__ == "__main__":
    serve()
