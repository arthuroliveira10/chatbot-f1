"""
Módulo de Configuração
======================
Este módulo gerencia todas as configurações do projeto, incluindo:
- Carregamento de variáveis de ambiente
- Validação de chaves de API
- Configurações gerais do sistema
"""

# Importa o módulo os para acessar variáveis de ambiente do sistema
import os
import re

# Importa a função load_dotenv para carregar variáveis do arquivo .env
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env na raiz do projeto
# Isso permite armazenar chaves secretas sem expô-las no código
load_dotenv()

# Obtém a chave da API Gemini do arquivo .env
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Valida se a chave da API Gemini foi configurada
if not GEMINI_API_KEY:
    raise ValueError("A chave GEMINI_API_KEY não foi definida no arquivo .env.")

# Valida o formato da chave da API Gemini
# Chaves do Google começam com "AIza" seguido de caracteres alfanuméricos
if not re.match(r'^AIza[A-Za-z0-9_-]{35}$', GEMINI_API_KEY):
    print(f"AVISO: Formato de GEMINI_API_KEY pode estar inválido. Esperado: AIza + 35 caracteres.")
    print(f"Chave atual tem {len(GEMINI_API_KEY)} caracteres.")

# Configurações do modelo de IA
# Modelo usado para processamento de linguagem natural
# Modelos disponíveis: gemini-2.0-flash (mais recente), gemini-1.5-flash (anterior)
MODEL_NAME = "gemini-2.0-flash"

# Caminho do diretório de cache do FastF1
CACHE_DIR = "cache"

