"""
Módulo de Processamento de Mensagens
=====================================
Este módulo contém a lógica principal de processamento de mensagens.
Responsável por:
- Identificar comandos específicos
- Processar e validar parâmetros
- Rotear mensagens para funções apropriadas
- Integrar IA quando necessário
- Gerenciar histórico de conversação
"""

from typing import List, Dict, Optional, Tuple
from utils.f1_data import (
    get_last_race_results,
    get_driver_lap_times,
    get_race_info,
    clear_cache,
)
from api.gemini_client import is_f1_question, ask_gemini, clear_response_cache
from utils.logger import setup_logger

# Configura o logger para este módulo
logger = setup_logger(__name__)

# Armazena o histórico de conversação (limite de 20 mensagens)
conversation_history: List[Dict[str, str]] = []
MAX_HISTORY = 20


def add_to_history(role: str, content: str) -> None:
    """
    Adiciona uma mensagem ao histórico de conversação.

    Args:
        role: Papel ('user' ou 'assistant')
        content: Conteúdo da mensagem
    """
    conversation_history.append({'role': role, 'content': content})

    # Mantém apenas as últimas MAX_HISTORY mensagens
    if len(conversation_history) > MAX_HISTORY:
        conversation_history.pop(0)

    logger.debug(f"Histórico atualizado. Total de mensagens: {len(conversation_history)}")


def get_recent_history(num_messages: int = 5) -> List[Dict[str, str]]:
    """
    Retorna as últimas N mensagens do histórico.

    Args:
        num_messages: Número de mensagens a retornar

    Returns:
        Lista com as últimas mensagens
    """
    return conversation_history[-num_messages:] if conversation_history else []


def process_message(msg: str, history: Optional[List] = None) -> str:
    """
    Processa a mensagem do usuário, identifica comandos e retorna a resposta apropriada.

    Esta função é o ponto central de processamento. Ela:
    1. Identifica comandos específicos (última corrida, voltas, info, limpar cache)
    2. Valida e extrai parâmetros dos comandos
    3. Chama as funções apropriadas para cada comando
    4. Se não for comando, verifica se é pergunta sobre F1 e usa IA

    Args:
        msg: A mensagem do usuário
        history: Histórico de conversa do Gradio (opcional)

    Returns:
        A resposta apropriada para a mensagem do usuário
    """
    # ========================================
    # TRATAMENTO DE ERRO GLOBAL
    # Isso garante que NENHUM erro apareça como "Error" no Gradio
    # ========================================
    try:
        logger.info(f"Mensagem recebida: '{msg[:100]}...'")

        # Adiciona mensagem do usuário ao histórico
        add_to_history('user', msg)

        # Converte a mensagem para minúsculas e remove espaços nas extremidades
        msg_lower = msg.lower().strip()

        # Divide a mensagem em tokens (palavras) separados por espaços
        tokens = msg.split()

        # ==========================================
        # COMANDO: Limpar Cache
        # ==========================================
        if msg_lower == "limpar cache":
            logger.info("Comando identificado: 'limpar cache'")

            # Limpa cache do FastF1 e da IA
            f1_result = clear_cache()
            ai_result = clear_response_cache()

            response = f"{f1_result}\n{ai_result}"
            add_to_history('assistant', response)
            return response

        # ==========================================
        # COMANDO: Última Corrida
        # ==========================================
        if "última corrida" in msg_lower or "ultima corrida" in msg_lower:
            logger.info("Comando identificado: 'última corrida'")

            response = get_last_race_results()
            logger.debug(f"Resposta gerada ({len(response)} caracteres)")

            add_to_history('assistant', response)
            return response

        # ==========================================
        # COMANDO: Voltas
        # ==========================================
        # Formato: "voltas <ano> <GP> <código_piloto>"
        if tokens and tokens[0].lower() == "voltas" and len(tokens) >= 4:
            logger.info(f"Comando identificado: 'voltas' com {len(tokens)} tokens")

            try:
                year = int(tokens[1])
                driver = tokens[-1].upper()
                gp = " ".join(tokens[2:-1])

                logger.debug(f"Parâmetros: ano={year}, GP={gp}, piloto={driver}")

                response = get_driver_lap_times(year, gp, driver)
                add_to_history('assistant', response)
                return response

            except (ValueError, IndexError) as e:
                logger.warning(f"Erro ao processar comando 'voltas': {e}")

                response = (
                    "Formato incorreto. Use: `voltas <ano> <GP> <código_piloto>`\n"
                    "Exemplos:\n"
                    "- `voltas 2023 Monza VER`\n"
                    "- `voltas 2023 Saudi Arabia HAM`"
                )
                add_to_history('assistant', response)
                return response

        # ==========================================
        # COMANDO: Info
        # ==========================================
        # Formato: "info <ano> <GP>"
        if tokens and tokens[0].lower() == "info" and len(tokens) >= 3:
            logger.info(f"Comando identificado: 'info' com {len(tokens)} tokens")

            try:
                year = int(tokens[1])
                gp = " ".join(tokens[2:])

                logger.debug(f"Parâmetros: ano={year}, GP={gp}")

                response = get_race_info(year, gp)
                add_to_history('assistant', response)
                return response

            except (ValueError, IndexError) as e:
                logger.warning(f"Erro ao processar comando 'info': {e}")

                response = (
                    "Formato incorreto. Use: `info <ano> <GP>`\n"
                    "Exemplos:\n"
                    "- `info 2024 Bahrain`\n"
                    "- `info 2024 Saudi Arabia`"
                )
                add_to_history('assistant', response)
                return response

        # ==========================================
        # PERGUNTA GERAL (usando IA)
        # ==========================================
        logger.info("Nenhum comando específico identificado. Verificando se é pergunta sobre F1.")

        if is_f1_question(msg):
            logger.info("Pergunta classificada como F1. Consultando IA...")

            try:
                response = ask_gemini(msg)
                add_to_history('assistant', response)
                return response

            except Exception as e:
                logger.error(f"Erro ao processar pergunta com IA: {e}", exc_info=True)

                response = "Ocorreu um erro ao processar sua pergunta com a IA. Tente novamente."
                add_to_history('assistant', response)
                return response

        else:
            logger.info("Pergunta não é sobre F1. Rejeitando.")

            response = (
                "Desculpe, só posso responder a perguntas sobre Fórmula 1.\n\n"
                "**Comandos disponíveis:**\n"
                "- `última corrida` - Resultados da última corrida\n"
                "- `voltas <ano> <GP> <piloto>` - Tempos de volta\n"
                "- `info <ano> <GP>` - Informações do GP\n"
                "- `limpar cache` - Limpa cache de dados\n\n"
                "Ou faça perguntas sobre F1, pilotos, equipes e circuitos!"
            )
            add_to_history('assistant', response)
            return response

    # ========================================
    # CAPTURA TODOS OS ERROS NÃO TRATADOS
    # ========================================
    except Exception as e:
        logger.error(f"ERRO CRÍTICO ao processar mensagem: {e}", exc_info=True)
        
        error_response = (
            "❌ **Ops! Algo deu errado.**\n\n"
            f"Erro: {str(e)}\n\n"
            "**Você pode:**\n"
            "1. Tentar reformular sua pergunta\n"
            "2. Usar um comando específico:\n"
            "   - `última corrida`\n"
            "   - `voltas 2023 Monza VER`\n"
            "   - `info 2024 Bahrain`\n"
            "3. `limpar cache` e tentar novamente\n\n"
            "Se o erro persistir, verifique:\n"
            "- Sua conexão com a internet\n"
            "- Se a chave API Gemini está configurada (.env)"
        )
        add_to_history('assistant', error_response)
        return error_response


def get_conversation_summary() -> str:
    """
    Retorna um resumo do histórico de conversação.

    Returns:
        Texto formatado com o resumo do histórico
    """
    if not conversation_history:
        return "Nenhuma conversa registrada ainda."

    summary = f"**Histórico de Conversação ({len(conversation_history)} mensagens):**\n\n"

    for i, msg in enumerate(conversation_history[-10:], 1):
        role_name = "Usuário" if msg['role'] == 'user' else "Assistente"
        content_preview = msg['content'][:50] + "..." if len(msg['content']) > 50 else msg['content']
        summary += f"{i}. **{role_name}:** {content_preview}\n"

    return summary


def clear_conversation_history() -> str:
    """
    Limpa o histórico de conversação.

    Returns:
        Mensagem de confirmação
    """
    global conversation_history
    count = len(conversation_history)
    conversation_history = []

    logger.info(f"Histórico de conversação limpo ({count} mensagens removidas)")
    return f"Histórico de conversação limpo! ({count} mensagens removidas)"
