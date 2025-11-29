"""
Testes para Dados F1
=====================
Testa funções de busca de dados do FastF1.
"""

import pytest
from utils.f1_data import clear_cache


class TestF1Data:
    """Testes para funções de dados F1."""

    def test_clear_cache(self):
        """Testa limpeza do cache do FastF1."""
        result = clear_cache()
        assert result is not None
        assert isinstance(result, str)
        # Deve conter mensagem de sucesso ou erro
        assert "cache" in result.lower()

    # Nota: Testes de get_last_race_results, get_driver_lap_times e get_race_info
    # são omitidos por padrão pois fazem download de dados reais da internet
    # e podem demorar muito. Descomente para testar:

    # def test_get_last_race_results(self):
    #     """Testa busca da última corrida."""
    #     from utils.f1_data import get_last_race_results
    #     result = get_last_race_results()
    #     assert result is not None
    #     assert isinstance(result, str)

    # def test_get_driver_lap_times(self):
    #     """Testa busca de tempos de volta."""
    #     from utils.f1_data import get_driver_lap_times
    #     result = get_driver_lap_times(2023, "Monza", "VER")
    #     assert result is not None
    #     assert isinstance(result, str)

    # def test_get_race_info(self):
    #     """Testa busca de informações do GP."""
    #     from utils.f1_data import get_race_info
    #     result = get_race_info(2024, "Bahrain")
    #     assert result is not None
    #     assert isinstance(result, str)
