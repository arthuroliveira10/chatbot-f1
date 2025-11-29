"""
Módulo de Interface do Usuário
================================
Este módulo gerencia a interface web usando Gradio.
Responsável por:
- Criar e configurar a interface de chat
- Conectar a interface ao processador de mensagens
- Gerenciar o ciclo de vida da aplicação
"""

import gradio as gr
from backend.message_processor import process_message
from utils.logger import setup_logger

# Configura o logger para este módulo
logger = setup_logger(__name__)


def create_interface():
    """
    Cria e configura a interface do Gradio.

    Returns:
        gr.ChatInterface: Interface de chat configurada
    """
    logger.info("Criando interface Gradio...")

    # Cria uma interface de chat usando Gradio (versão simplificada e compatível)
    iface = gr.ChatInterface(
        fn=process_message,
        title="🏎️ Chatbot de Fórmula 1",
        description=(
            "**Desenvolvido com Gradio, Gemini e FastF1.**\n\n"
            "Pergunte sobre corridas, pilotos, equipes e estatísticas da F1!\n\n"
            "**💡 Dicas:**\n"
            "- Use comandos específicos para dados precisos\n"
            "- Faça perguntas gerais para respostas da IA\n"
            "- O sistema usa cache inteligente para respostas mais rápidas"
        ),
        examples=[
            "Última corrida",
            "Voltas 2023 Monza LEC",
            "Info 2024 Silverstone",
            "Quem é o campeão de 2023?",
            "Quais são os pilotos da Ferrari em 2024?",
            "Como funciona o DRS?",
            "Limpar cache",
        ],
    )

    logger.info("Interface Gradio criada com sucesso")
    return iface


def main():
    """
    Função principal que inicia a aplicação.
    Esta função é executada quando o script é rodado diretamente.
    """
    logger.info("=== Iniciando Chatbot de Fórmula 1 ===")

    try:
        # Cria a interface
        interface = create_interface()

        # Inicia o servidor Gradio
        logger.info("Iniciando servidor Gradio...")
        interface.launch(
            server_name="127.0.0.1",  # Localhost apenas
            share=False,              # Não compartilhar publicamente
            show_error=True,          # Mostra erros detalhados
            inbrowser=True,           # Abre automaticamente no navegador
        )

    except KeyboardInterrupt:
        logger.info("Aplicação encerrada pelo usuário (Ctrl+C)")
    except Exception as e:
        logger.error(f"Erro fatal ao iniciar aplicação: {e}", exc_info=True)
        raise


# Verifica se este arquivo está sendo executado diretamente
if __name__ == "__main__":
    main()
