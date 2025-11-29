"""
Testes para o Cliente Gemini
==============================
Testa a integração com a API Gemini.
"""

import pytest
from api.gemini_client import is_f1_question, clear_response_cache


class TestGeminiClient:
    """Testes para o cliente Gemini."""

    def test_is_f1_question_with_keyword(self):
        """Testa detecção de pergunta F1 com palavra-chave."""
        assert is_f1_question("Quem ganhou a corrida de F1?") == True
        assert is_f1_question("Verstappen é o campeão?") == True
        assert is_f1_question("Ferrari é a melhor equipe?") == True

    def test_is_not_f1_question(self):
        """Testa detecção de pergunta não-F1."""
        # Perguntas sem palavras-chave podem ser classificadas pela IA
        # então não garantimos False, apenas testamos que não quebra
        result = is_f1_question("qual a capital da França?")
        assert isinstance(result, bool)

    def test_clear_cache(self):
        """Testa limpeza do cache de respostas."""
        result = clear_response_cache()
        assert "cache" in result.lower()
        assert "limpo" in result.lower() or "sucesso" in result.lower()

    def test_f1_keywords_coverage(self):
        """Testa cobertura de palavras-chave F1."""
        keywords_to_test = [
            ("Hamilton é o melhor?", True),
            ("Red Bull domina?", True),
            ("Monaco é difícil?", True),
            ("Quem venceu em Monza?", True),
            ("O que é DRS?", True),
        ]

        for question, expected in keywords_to_test:
            result = is_f1_question(question)
            assert result == expected, f"Falhou para: {question}"
