"""
Módulo de Logging
==================
Este módulo configura o sistema de logging profissional para todo o projeto.
Responsável por:
- Configurar formatação de logs
- Definir níveis de logging
- Gerenciar saída de logs (console e arquivo)
"""

import logging
import os
from datetime import datetime

# Cria diretório de logs se não existir
LOG_DIR = "logs"
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# Nome do arquivo de log com data
LOG_FILE = os.path.join(LOG_DIR, f"chatbot_{datetime.now().strftime('%Y%m%d')}.log")

# Formato dos logs
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
DATE_FORMAT = '%Y-%m-%d %H:%M:%S'


def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """
    Configura e retorna um logger personalizado.

    Args:
        name: Nome do logger (geralmente __name__ do módulo)
        level: Nível de logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)

    Returns:
        Logger configurado
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Remove handlers existentes para evitar duplicação
    if logger.handlers:
        logger.handlers.clear()

    # Handler para console (colorido)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_formatter = logging.Formatter(LOG_FORMAT, DATE_FORMAT)
    console_handler.setFormatter(console_formatter)

    # Handler para arquivo
    file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)  # Arquivo registra tudo
    file_formatter = logging.Formatter(LOG_FORMAT, DATE_FORMAT)
    file_handler.setFormatter(file_formatter)

    # Adiciona handlers ao logger
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger


# Logger padrão para o módulo
logger = setup_logger(__name__)
