"""
Módulo de Rate Limiting
========================
Este módulo implementa controle de taxa de requisições para APIs.
Responsável por:
- Limitar chamadas à API por minuto
- Evitar exceder limites de rate da API
- Gerenciar janelas de tempo
"""

import time
from datetime import datetime, timedelta
from typing import List
from utils.logger import setup_logger

logger = setup_logger(__name__)


class RateLimiter:
    """
    Controla a taxa de chamadas para evitar exceder limites de API.
    """

    def __init__(self, calls_per_minute: int = 15):
        """
        Inicializa o rate limiter.

        Args:
            calls_per_minute: Número máximo de chamadas permitidas por minuto
        """
        self.calls: List[datetime] = []
        self.limit = calls_per_minute
        logger.info(f"RateLimiter inicializado com limite de {calls_per_minute} chamadas/minuto")

    def wait_if_needed(self) -> None:
        """
        Verifica se precisa aguardar antes de fazer uma nova chamada.
        Se o limite foi atingido, aguarda até que seja possível fazer nova chamada.
        """
        now = datetime.now()

        # Remove chamadas com mais de 1 minuto
        self.calls = [call_time for call_time in self.calls
                      if (now - call_time) < timedelta(minutes=1)]

        # Se atingiu o limite, aguarda
        if len(self.calls) >= self.limit:
            oldest_call = self.calls[0]
            wait_until = oldest_call + timedelta(minutes=1)
            sleep_time = (wait_until - now).total_seconds()

            if sleep_time > 0:
                logger.warning(f"Limite de rate atingido. Aguardando {sleep_time:.1f} segundos...")
                time.sleep(sleep_time)

                # Limpa chamadas antigas após espera
                now = datetime.now()
                self.calls = [call_time for call_time in self.calls
                              if (now - call_time) < timedelta(minutes=1)]

        # Registra a nova chamada
        self.calls.append(now)
        logger.debug(f"Chamada registrada. Total nos últimos 60s: {len(self.calls)}/{self.limit}")

    def get_remaining_calls(self) -> int:
        """
        Retorna o número de chamadas restantes no minuto atual.

        Returns:
            Número de chamadas disponíveis
        """
        now = datetime.now()
        self.calls = [call_time for call_time in self.calls
                      if (now - call_time) < timedelta(minutes=1)]
        return self.limit - len(self.calls)


# Instância global do rate limiter para a API Gemini
gemini_rate_limiter = RateLimiter(calls_per_minute=15)
