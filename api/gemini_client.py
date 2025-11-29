"""
Módulo de Cliente Gemini API
===========================
Este módulo gerencia todas as interações com a API Gemini do Google.
Responsável por:
- Classificar se perguntas são sobre F1
- Gerar respostas usando IA
- Tratamento de erros da API
- Cache de respostas
- Rate limiting
"""

from typing import Optional
from functools import lru_cache
import google.generativeai as genai
from google.api_core import exceptions as google_exceptions

from config.settings import GEMINI_API_KEY, MODEL_NAME
from utils.logger import setup_logger
from utils.rate_limiter import gemini_rate_limiter

# Configura o logger para este módulo
logger = setup_logger(__name__)

# Configura a API do Gemini com a chave
try:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(MODEL_NAME)
    logger.info(f"Cliente Gemini inicializado com sucesso. Modelo: {MODEL_NAME}")
except Exception as e:
    logger.error(f"Erro ao inicializar o cliente Gemini: {e}")
    model = None


def is_f1_question(message: str) -> bool:
    """
    Verifica se uma pergunta é sobre Fórmula 1 usando palavras-chave e IA.

    Primeiro tenta com palavras-chave (rápido).
    Se não encontrar palavras-chave, usa a IA para classificar (mais preciso).

    Args:
        message: A mensagem do usuário a ser classificada

    Returns:
        True se a pergunta é sobre F1, False caso contrário
    """
    logger.debug(f"Verificando se a pergunta é sobre F1: '{message[:50]}...'")

    # Converte para minúsculas para comparação case-insensitive
    msg_lower = message.lower()

    # Palavras-chave relacionadas a Fórmula 1
    f1_keywords = [
        'f1', 'fórmula 1', 'formula 1', 'formula1', 'fórmula1',
        'verstappen', 'hamilton', 'leclerc', 'sainz', 'norris', 'piastri',
        'alonso', 'russell', 'perez', 'vettel', 'schumacher', 'senna',
        'ferrari', 'mercedes', 'red bull', 'mclaren', 'alpine', 'aston martin',
        'williams', 'haas', 'alfa romeo', 'alphatauri', 'renault', 'racing bulls',
        'monaco', 'monza', 'silverstone', 'spa', 'suzuka', 'interlagos',
        'bahrain', 'jeddah', 'imola', 'miami', 'barcelona', 'canada',
        'austria', 'hungaroring', 'zandvoort', 'singapura', 'singapore',
        'austin', 'méxico', 'mexico', 'brasil', 'abu dhabi', 'las vegas',
        'corrida', 'gp', 'grande prêmio', 'grande premio', 'grand prix',
        'piloto', 'pilotos', 'campeonato', 'pole position', 'pit stop',
        'volta', 'voltas', 'qualificação', 'qualificacao', 'treino',
        'pódio', 'podio', 'circuito', 'pista', 'tempo', 'pontos',
        'constructors', 'construtores', 'drs', 'kers', 'safety car',
        'bandeira', 'largada', 'chegada', 'ultrapassagem', 'overtake'
    ]

    # Verifica se alguma palavra-chave está presente
    for keyword in f1_keywords:
        if keyword in msg_lower:
            logger.info(f"Palavra-chave F1 encontrada: '{keyword}'")
            return True

    # Se não encontrou palavras-chave, usa IA para classificar
    logger.debug("Nenhuma palavra-chave encontrada. Usando IA para classificar...")

    try:
        # Usa IA para classificar (mais preciso, mas mais lento)
        is_f1 = _classify_with_ai(message)
        logger.info(f"Classificação por IA: {'F1' if is_f1 else 'Não F1'}")
        return is_f1
    except Exception as e:
        logger.warning(f"Erro ao classificar com IA: {e}. Retornando False.")
        return False


def _classify_with_ai(message: str) -> bool:
    """
    Usa a IA para classificar se a mensagem é sobre F1.

    Args:
        message: Mensagem a ser classificada

    Returns:
        True se for sobre F1, False caso contrário
    """
    if not model:
        logger.warning("Modelo não disponível para classificação.")
        return False

    try:
        # Aguarda se necessário para respeitar rate limit
        gemini_rate_limiter.wait_if_needed()

        prompt = (
            f"A seguinte pergunta é sobre Fórmula 1, corridas, pilotos, equipes ou circuitos? "
            f"Responda apenas 'SIM' ou 'NÃO'.\n\nPergunta: {message}"
        )

        response = model.generate_content(prompt)
        result = response.text.strip().upper()

        return 'SIM' in result

    except Exception as e:
        logger.error(f"Erro na classificação com IA: {e}")
        return False


@lru_cache(maxsize=100)
def _cached_ask_gemini(message: str) -> str:
    """
    Versão cacheada da função ask_gemini.
    Usa LRU cache para armazenar até 100 respostas recentes.

    Args:
        message: A pergunta do usuário sobre F1

    Returns:
        A resposta da IA em português
    """
    return _ask_gemini_internal(message)


def ask_gemini(message: str, use_cache: bool = False) -> str:
    """
    Envia uma mensagem para a API Gemini e retorna a resposta da IA.

    Args:
        message: A pergunta do usuário sobre F1
        use_cache: Se True, usa cache para respostas repetidas (DESABILITADO TEMPORARIAMENTE)

    Returns:
        A resposta da IA em português
    """
    logger.info(f"Consultando Gemini: '{message[:50]}...'")

    try:
        # Cache desabilitado temporariamente para evitar erros
        return _ask_gemini_internal(message)
    except Exception as e:
        logger.error(f"Erro ao consultar Gemini: {e}")
        return (
            "⚠️ **A API Gemini está temporariamente indisponível.**\n\n"
            "Isso pode acontecer se:\n"
            "- A chave da API está inválida\n"
            "- O modelo especificado não existe\n"
            "- Há problemas de conexão\n\n"
            "**Você ainda pode usar os comandos:**\n"
            "- `última corrida` - Ver resultados da última corrida\n"
            "- `voltas 2023 Monza VER` - Ver tempos de volta\n"
            "- `info 2024 Bahrain` - Ver informações do GP\n"
            "- `limpar cache` - Limpar cache\n\n"
            "**Para resolver:**\n"
            "1. Verifique sua chave em: https://aistudio.google.com/app/apikey\n"
            "2. Atualize o arquivo .env com a chave correta\n"
            "3. Reinicie a aplicação"
        )


def _ask_gemini_internal(message: str) -> str:
    """
    Implementação interna da consulta ao Gemini (sem cache).

    Args:
        message: A pergunta do usuário sobre F1

    Returns:
        A resposta da IA em português
    """
    if not model:
        logger.error("Modelo Gemini não inicializado.")
        return "Desculpe, o serviço de IA não está configurado corretamente."

    try:
        # Aguarda se necessário para respeitar rate limit
        gemini_rate_limiter.wait_if_needed()

        # Prompt do sistema para guiar a resposta da IA
        system_prompt = (
            "Você é um especialista APAIXONADO por Fórmula 1! 🏎️ "
            "Responda sempre em português de forma EMPOLGANTE, INTERATIVA e ENVOLVENTE. "
            "Use emojis quando apropriado para tornar as respostas mais dinâmicas. "
            "Seja conversacional e amigável, como se estivesse conversando com um amigo fã de F1. "
            "Compartilhe curiosidades interessantes quando relevante. "
            "Seus dados são muito recentes, então você pode falar sobre a temporada atual. "
            "Seja detalhado mas não muito longo - mantenha um equilíbrio entre informação e entretenimento!"
        )

        # Cria uma sessão de chat com o histórico do sistema
        chat = model.start_chat(history=[
            {'role': 'user', 'parts': [system_prompt]},
            {'role': 'model', 'parts': ["Opa! Fala, parceiro! 🏁 Sou LOUCO por Fórmula 1 e estou aqui pra te ajudar com tudo sobre esse esporte incrível! Pode perguntar à vontade sobre pilotos, corridas, curiosidades... Vamos lá! 🏎️💨"]}
        ])

        # Envia a mensagem do usuário
        response = chat.send_message(message)

        # Extrai o conteúdo da resposta
        result = response.text
        logger.info(f"Resposta recebida do Gemini ({len(result)} caracteres)")

        return result

    except google_exceptions.ResourceExhausted as e:
        logger.error(f"Limite de quota da API Gemini excedido: {e}")
        return (
            "Desculpe, o limite de uso da API foi atingido temporariamente. "
            "Por favor, tente novamente em alguns minutos."
        )

    except google_exceptions.InvalidArgument as e:
        logger.error(f"Argumento inválido para API Gemini: {e}")
        return "Desculpe, houve um erro ao processar sua pergunta. Tente reformular."

    except google_exceptions.PermissionDenied as e:
        logger.error(f"Permissão negada pela API Gemini: {e}")
        return (
            "Erro de autenticação com a API. "
            "Verifique se a chave da API está configurada corretamente."
        )

    except google_exceptions.NotFound as e:
        logger.error(f"Recurso não encontrado na API Gemini: {e}")
        return (
            "Erro 404: O modelo de IA especificado não foi encontrado. "
            "Verifique se o nome do modelo está correto nas configurações."
        )

    except google_exceptions.GoogleAPIError as e:
        logger.error(f"Erro da API Google: {e}")
        return f"Erro ao conectar com a API Gemini: {e}"

    except Exception as e:
        logger.error(f"Erro inesperado ao contatar o Gemini: {e}", exc_info=True)
        return f"Ocorreu um erro inesperado ao contatar a IA: {e}"


def clear_response_cache() -> str:
    """
    Limpa o cache de respostas do Gemini.

    Returns:
        Mensagem de confirmação
    """
    _cached_ask_gemini.cache_clear()
    logger.info("Cache de respostas do Gemini limpo")
    return "Cache de respostas da IA limpo com sucesso!"
