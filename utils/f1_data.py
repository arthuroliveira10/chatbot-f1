"""
Módulo de Dados F1
==================
Este módulo gerencia todas as interações com a biblioteca FastF1.
Responsável por:
- Obter resultados de corridas
- Buscar tempos de volta de pilotos
- Obter informações sobre GPs
- Gerenciar cache de dados
"""

from typing import Optional
import fastf1
from datetime import datetime

from config.settings import CACHE_DIR
from utils.logger import setup_logger
from utils.timeout_handler import TimeoutHandler, TimeoutError

# Configura o logger para este módulo
logger = setup_logger(__name__)

# Habilita o cache do FastF1 no diretório especificado
fastf1.Cache.enable_cache(CACHE_DIR)
logger.info(f"Cache do FastF1 habilitado em: {CACHE_DIR}")


def clear_cache() -> str:
    """
    Limpa todo o cache do FastF1.

    Returns:
        Mensagem de sucesso ou erro
    """
    try:
        logger.info("Limpando cache do FastF1...")
        fastf1.Cache.clear_cache(deep=True)
        logger.info("Cache do FastF1 limpo com sucesso")

        return "✅ Cache limpo com sucesso! Os próximos pedidos de dados baixarão as informações mais recentes."

    except Exception as e:
        logger.error(f"Erro ao limpar cache: {e}", exc_info=True)
        return f"❌ Ocorreu um erro ao limpar o cache: {e}"


def get_last_race_results() -> str:
    """
    Obtém os resultados da última corrida do ano atual.
    Se não houver dados para o ano atual, tenta o ano anterior.

    Returns:
        Tabela formatada em Markdown com os resultados
    """
    try:
        current_year = datetime.now().year
        year = current_year

        logger.info(f"Buscando última corrida do ano {year}...")

        # Função auxiliar para buscar com timeout
        def fetch_schedule():
            return fastf1.get_event_schedule(year)

        try:
            schedule = TimeoutHandler.run_with_timeout(fetch_schedule, timeout=30)
        except TimeoutError:
            logger.error("Timeout ao buscar calendário")
            return "⏱️ A busca demorou muito tempo. Tente novamente em alguns instantes."

        races = schedule[schedule['EventFormat'] == 'race']

        if races.empty:
            logger.warning(f"Nenhuma corrida encontrada para {year}. Tentando ano anterior...")
            previous_year = current_year - 1

            try:
                def fetch_previous_schedule():
                    return fastf1.get_event_schedule(previous_year)

                schedule = TimeoutHandler.run_with_timeout(fetch_previous_schedule, timeout=30)
                races = schedule[schedule['EventFormat'] == 'race']

                if races.empty:
                    logger.warning(f"Nenhuma corrida encontrada para {previous_year} também")
                    return (
                        f"**Nenhuma corrida encontrada para {current_year}.**\n\n"
                        f"O FastF1 ainda não possui dados disponíveis para {current_year}. "
                        f"Tente usar o comando `info` ou `voltas` com um ano específico "
                        f"(ex: `info {previous_year} Bahrain`).\n\n"
                        f"**Dica:** Para informações sobre a temporada atual de {current_year}, "
                        f"faça uma pergunta geral como 'Quais são as corridas de F1 em {current_year}?'"
                    )
                else:
                    year = previous_year
                    logger.info(f"Usando dados de {year}")

            except TimeoutError:
                logger.error("Timeout ao buscar ano anterior")
                return "⏱️ A busca demorou muito tempo. Tente novamente."
            except Exception as e:
                logger.error(f"Erro ao buscar ano anterior: {e}")
                return (
                    f"**Nenhuma corrida encontrada para {current_year}.**\n\n"
                    f"Erro ao buscar dados: {e}"
                )

        last_event = races.iloc[-1]
        logger.info(f"Última corrida: {last_event['EventName']} {year}")

        # Função auxiliar para carregar sessão com timeout
        def load_session():
            session = fastf1.get_session(year, last_event['EventName'], "R")
            session.load()
            return session

        try:
            session = TimeoutHandler.run_with_timeout(load_session, timeout=60)
        except TimeoutError:
            logger.error("Timeout ao carregar dados da sessão")
            return "⏱️ O carregamento dos dados da corrida demorou muito. Tente novamente."

        results = session.results[['Abbreviation', 'Position', 'Time', 'Status']]

        # Monta tabela em Markdown
        table = f"## 🏁 Resultados: {last_event['EventName']} {year}\n\n"
        table += "| Pos | Piloto | Tempo/Status |\n|:---:|:---:|---|\n"

        for _, row in results.iterrows():
            time_or_status = row['Time'] if row['Status'] == 'Finished' else row['Status']
            table += f"| {int(row['Position'])} | {row['Abbreviation']} | {time_or_status} |\n"

        logger.info(f"Resultados obtidos com sucesso ({len(results)} pilotos)")
        return table

    except Exception as e:
        logger.error(f"Erro ao obter resultados da última corrida: {e}", exc_info=True)
        return f"❌ Erro ao obter resultados da última corrida: {e}"


def get_driver_lap_times(year: int, grand_prix: str, driver_code: str) -> str:
    """
    Obtém os tempos de volta de um piloto específico em um GP.

    Args:
        year: Ano da corrida (ex: 2023)
        grand_prix: Nome do GP (ex: "Monza", "Saudi Arabia")
        driver_code: Código do piloto (ex: "VER", "HAM")

    Returns:
        Tabela formatada em Markdown com os tempos de volta
    """
    try:
        logger.info(f"Buscando voltas de {driver_code} no GP {grand_prix} {year}...")

        # Função auxiliar para carregar sessão com timeout
        def load_session():
            session = fastf1.get_session(year, grand_prix, "R")
            session.load()
            return session

        try:
            session = TimeoutHandler.run_with_timeout(load_session, timeout=60)
        except TimeoutError:
            logger.error("Timeout ao carregar sessão")
            return "⏱️ O carregamento dos dados demorou muito. Tente novamente."

        laps = session.laps.pick_driver(driver_code)

        if laps.empty:
            logger.warning(f"Nenhum dado encontrado para {driver_code}")
            return f"❌ Nenhum dado encontrado para {driver_code} no GP {grand_prix} de {year}."

        summary = laps[['LapNumber', 'LapTime']].head(10)

        # Monta tabela em Markdown
        table = f"## ⏱️ Tempos de Volta - {driver_code}\n"
        table += f"**GP {grand_prix} {year}** (primeiras 10 voltas)\n\n"
        table += "| Volta | Tempo |\n|:---:|---|\n"

        for _, row in summary.iterrows():
            table += f"| {int(row['LapNumber'])} | {row['LapTime']} |\n"

        logger.info(f"Tempos de volta obtidos ({len(summary)} voltas)")
        return table

    except Exception as e:
        logger.error(f"Erro ao obter tempos de volta: {e}", exc_info=True)
        return f"❌ Erro ao obter tempos de volta: {e}\n\nVerifique o ano, GP e código do piloto."


def get_race_info(year: int, grand_prix: str) -> str:
    """
    Obtém informações gerais sobre um GP específico.

    Args:
        year: Ano da corrida (ex: 2024)
        grand_prix: Nome do GP (ex: "Bahrain", "Saudi Arabia")

    Returns:
        Informações formatadas em Markdown sobre o GP
    """
    try:
        logger.info(f"Buscando informações do GP {grand_prix} {year}...")

        # Função auxiliar para carregar sessão com timeout
        def load_session():
            session = fastf1.get_session(year, grand_prix, "R")
            session.load()
            return session

        try:
            session = TimeoutHandler.run_with_timeout(load_session, timeout=60)
        except TimeoutError:
            logger.error("Timeout ao carregar informações")
            return "⏱️ A busca das informações demorou muito. Tente novamente."

        # Monta informações em Markdown
        info = f"## 🏎️ Informações do GP {grand_prix} {year}\n\n"
        info += f"**📍 Circuito:** {session.event['Location']}\n"
        info += f"**🌍 País:** {session.event['Country']}\n"
        info += f"**📅 Data:** {session.event['SessionStartTime'].strftime('%d/%m/%Y')}\n"

        logger.info("Informações do GP obtidas com sucesso")
        return info

    except Exception as e:
        logger.error(f"Erro ao obter informações da corrida: {e}", exc_info=True)
        return f"❌ Erro ao obter informações da corrida: {e}\n\nVerifique o ano e o nome do GP."
