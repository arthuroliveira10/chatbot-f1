# Chatbot de Fórmula 1 — Gradio + Gemini + FastF1

Um chatbot sobre Fórmula 1, desenvolvido com **Gemini**,
**Gradio** para interface e **FastF1** para dados reais da categoria.

Este projeto permite perguntar sobre corridas, pilotos, estatísticas, tempos de volta e informações técnicas da F1.

---

## Funcionalidades

- Responde perguntas gerais sobre Fórmula 1 usando IA
- Consulta resultados da última corrida
- Obtém tempos de volta de pilotos usando FastF1
- Exibe informações de GPs (ano, local, data)
- Limpa o cache de dados do FastF1

---

## Estrutura do Projeto
```
Chatbot_F1/
│── main.py                 # Ponto de entrada principal
│── requirements.txt        # Dependências do projeto
│── .env                   # Arquivo de configuração (criar manualmente)
│── cache/                 # Cache do FastF1
│
├── config/                # Configurações do projeto
│   ├── __init__.py
│   └── settings.py        # Variáveis de ambiente e configurações
│
├── api/                   # Integrações com APIs externas
│   ├── __init__.py
│   └── gemini_client.py     # Cliente da API Gemini (IA)
│
├── utils/                 # Utilitários e helpers
│   ├── __init__.py
│   └── f1_data.py         # Funções para buscar dados F1 (FastF1)
│
├── backend/               # Lógica de negócio
│   ├── __init__.py
│   └── message_processor.py  # Processamento de mensagens e comandos
│
└── frontend/              # Interface do usuário
    ├── __init__.py
    └── app.py             # Interface Gradio
```

### Descrição das Pastas

- **config/**: Gerencia todas as configurações (API keys, modelos, timeouts)
- **api/**: Integrações com APIs externas (Gemini para IA)
- **utils/**: Funções utilitárias para buscar dados da F1
- **backend/**: Lógica principal de processamento de mensagens e comandos
- **frontend/**: Interface web usando Gradio

---

## Tecnologias

| Tecnologia | Descrição |
|-----------|-----------| | **Python** | Linguagem de programação |
| **Gradio** | Framework para interface web |
| **Gemini API** | API de IA para respostas |
| **FastF1** | Biblioteca para dados de Fórmula 1 |
| **python-dotenv** | Gerenciamento de variáveis de ambiente |

## Instalação

Clone o repositório:

```bash
git clone https://github.com/DITTOio/Chatbot_F1.git
cd Chatbot_F1
```

Instale as dependências:
```bash
pip install -r requirements.txt
```

## Configuração da API Gemini

Crie o arquivo `.env` na raiz do projeto:

```bash
GEMINI_API_KEY=sua_chave_aqui
```

A chave pode ser criada em:
https://aistudio.google.com/app/apikey

## Como rodar o projeto

Execute:
```bash
python main.py
```

**Nota:** O arquivo `main.py` é o ponto de entrada principal. Ele importa e executa a interface do frontend.

Acesse no navegador a URL que será exibida no terminal (geralmente: http://localhost:7860/)

## Comandos Disponíveis

- `última corrida` - Mostra os resultados da última corrida
- `voltas <ano> <GP> <código_piloto>` - Exibe tempos de volta (ex: `voltas 2023 Monza VER` ou `voltas 2023 Saudi Arabia VER`)
- `info <ano> <GP>` - Mostra informações do GP (ex: `info 2024 Bahrain` ou `info 2024 Saudi Arabia`)
- `limpar cache` - Limpa o cache do FastF1

---

## 📚 Documentação Completa

Para documentação técnica detalhada do projeto (arquitetura, componentes, fluxo de funcionamento, etc.), consulte:

**[APRESENTACAO_PROJETO.md](APRESENTACAO_PROJETO.md)** - Documentação completa para apresentação acadêmica

Inclui:
- Visão geral e objetivos
- Tecnologias detalhadas
- Arquitetura do sistema
- Todos os componentes explicados
- Funcionalidades implementadas
- Fluxo de funcionamento completo
- Tratamento de erros
- Sistema de logging
- Testes automatizados
- Decisões de design
- Guia de instalação passo a passo

---


