import time
from concurrent import futures
import logging

import grpc

import calculator_pb2
import calculator_pb2_grpc

# Configuração global de logging: timestamp, nível, nome, mensagem
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("calculator-server")


class CalculatorServicer(calculator_pb2_grpc.CalculatorServicer):
    def _log_request(self, method_name: str, request, result=None, error_msg=None, context=None):
        """Função auxiliar pra deixar o log padrão."""
        peer = context.peer() if context is not None else "unknown-peer"

        if error_msg:
            logger.error(
                "%s from %s | a=%s b=%s | ERROR=%s",
                method_name,
                peer,
                getattr(request, "a", None),
                getattr(request, "b", None),
                error_msg,
            )
        else:
            logger.info(
                "%s from %s | a=%s b=%s | result=%s",
                method_name,
                peer,
                getattr(request, "a", None),
                getattr(request, "b", None),
                result,
            )

    def Add(self, request, context):
        result = request.a + request.b
        self._log_request("Add", request, result=result, context=context)
        return calculator_pb2.UnaryResult(result=result, error="")

    def Sub(self, request, context):
        result = request.a - request.b
        self._log_request("Sub", request, result=result, context=context)
        return calculator_pb2.UnaryResult(result=result, error="")

    def Mul(self, request, context):
        result = request.a * request.b
        self._log_request("Mul", request, result=result, context=context)
        return calculator_pb2.UnaryResult(result=result, error="")

    def Div(self, request, context):
        if request.b == 0:
            error_msg = "Divisão por zero não é permitida"
            self._log_request("Div", request, error_msg=error_msg, context=context)
            return calculator_pb2.UnaryResult(
                result=0.0,
                error=error_msg,
            )

        result = request.a / request.b
        self._log_request("Div", request, result=result, context=context)
        return calculator_pb2.UnaryResult(result=result, error="")


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    calculator_pb2_grpc.add_CalculatorServicer_to_server(
        CalculatorServicer(), server
    )
    server.add_insecure_port("[::]:50051")
    logger.info("Servidor de calculadora iniciando na porta 50051...")
    server.start()
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        logger.info("Servidor de calculadora desligando...")
        server.stop(0)


if __name__ == "__main__":
    serve()
