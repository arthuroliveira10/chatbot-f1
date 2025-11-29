"""
Módulo de Timeout Handler
==========================
Este módulo fornece funcionalidade de timeout para operações longas.
Responsável por:
- Implementar timeout para operações síncronas
- Evitar travamento em operações lentas do FastF1
"""

import threading
from typing import Callable, Any, Optional
from utils.logger import setup_logger

logger = setup_logger(__name__)


class TimeoutError(Exception):
    """Exceção lançada quando uma operação excede o tempo limite."""
    pass


class TimeoutHandler:
    """
    Gerencia timeout para operações que podem demorar muito.
    """

    @staticmethod
    def run_with_timeout(func: Callable, args: tuple = (), kwargs: dict = None,
                        timeout: int = 30) -> Any:
        """
        Executa uma função com timeout.

        Args:
            func: Função a ser executada
            args: Argumentos posicionais
            kwargs: Argumentos nomeados
            timeout: Tempo limite em segundos

        Returns:
            Resultado da função

        Raises:
            TimeoutError: Se a função exceder o tempo limite
        """
        if kwargs is None:
            kwargs = {}

        result = [TimeoutError(f"Operação excedeu o tempo limite de {timeout}s")]

        def target():
            try:
                result[0] = func(*args, **kwargs)
            except Exception as e:
                result[0] = e
                logger.error(f"Erro durante execução com timeout: {e}")

        thread = threading.Thread(target=target)
        thread.daemon = True
        thread.start()
        thread.join(timeout)

        if thread.is_alive():
            logger.warning(f"Timeout atingido após {timeout}s para {func.__name__}")
            raise TimeoutError(f"Operação '{func.__name__}' excedeu o tempo limite de {timeout}s")

        if isinstance(result[0], Exception):
            raise result[0]

        return result[0]
