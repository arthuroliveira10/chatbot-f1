"""
Testes para o Processador de Mensagens
=======================================
Testa a lógica de processamento de comandos e mensagens.
"""

import pytest
from backend.message_processor import process_message, clear_conversation_history


class TestMessageProcessor:
    """Testes para o processador de mensagens."""

    def setup_method(self):
        """Limpa histórico antes de cada teste."""
        clear_conversation_history()

    def test_ultima_corrida_command(self):
        """Testa o comando 'última corrida'."""
        response = process_message("última corrida", [])
        assert response is not None
        assert len(response) > 0
        # Deve conter uma tabela ou mensagem de erro
        assert "|" in response or "erro" in response.lower() or "nenhuma" in response.lower()

    def test_voltas_command_valid(self):
        """Testa o comando 'voltas' com parâmetros válidos."""
        response = process_message("voltas 2023 Monza VER", [])
        assert response is not None
        # Deve conter resultado ou erro
        assert "volta" in response.lower() or "erro" in response.lower()

    def test_voltas_command_invalid(self):
        """Testa o comando 'voltas' com parâmetros inválidos."""
        response = process_message("voltas 2023", [])
        assert "formato incorreto" in response.lower()
        assert "exemplo" in response.lower()

    def test_info_command_valid(self):
        """Testa o comando 'info' com parâmetros válidos."""
        response = process_message("info 2024 Bahrain", [])
        assert response is not None
        assert "bahrain" in response.lower() or "erro" in response.lower()

    def test_info_command_invalid(self):
        """Testa o comando 'info' com parâmetros inválidos."""
        response = process_message("info 2024", [])
        assert "formato incorreto" in response.lower()

    def test_limpar_cache_command(self):
        """Testa o comando 'limpar cache'."""
        response = process_message("limpar cache", [])
        assert "cache" in response.lower()
        assert "limpo" in response.lower() or "sucesso" in response.lower()

    def test_f1_question(self):
        """Testa pergunta sobre F1."""
        response = process_message("Quem é o campeão de 2023?", [])
        assert response is not None
        assert len(response) > 0
        # Deve responder ou informar erro
        assert "verstappen" in response.lower() or "erro" in response.lower() or "max" in response.lower()

    def test_non_f1_question(self):
        """Testa pergunta não relacionada a F1."""
        response = process_message("qual a capital da França?", [])
        assert "só posso responder" in response.lower() or "fórmula 1" in response.lower()

    def test_conversation_history(self):
        """Testa se o histórico de conversação está funcionando."""
        process_message("teste 1", [])
        process_message("teste 2", [])

        from backend.message_processor import conversation_history
        assert len(conversation_history) >= 4  # 2 user + 2 assistant

    def test_clear_history(self):
        """Testa limpeza do histórico."""
        process_message("teste", [])
        result = clear_conversation_history()

        assert "limpo" in result.lower()

        from backend.message_processor import conversation_history
        assert len(conversation_history) == 0
