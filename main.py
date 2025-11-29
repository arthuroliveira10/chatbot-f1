"""
Arquivo Principal do Projeto
=============================
Este é o ponto de entrada principal da aplicação.
Execute este arquivo para iniciar o chatbot.

Uso:
    python main.py
"""

# Importa e executa a função main do módulo frontend
# Isso mantém a estrutura organizada e permite importar o app em outros contextos
from frontend.app import main

# Executa a função main quando o script é rodado diretamente
if __name__ == "__main__":
    main()

