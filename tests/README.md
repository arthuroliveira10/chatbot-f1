# Testes Automatizados

Este diretório contém os testes automatizados do projeto.

## Como Executar os Testes

### Instalando pytest

```bash
pip install pytest pytest-cov
```

### Executando todos os testes

```bash
pytest tests/
```

### Executando com relatório de cobertura

```bash
pytest tests/ --cov=. --cov-report=html
```

### Executando testes específicos

```bash
# Apenas testes do message_processor
pytest tests/test_message_processor.py

# Apenas testes do gemini_client
pytest tests/test_gemini_client.py

# Apenas testes do f1_data
pytest tests/test_f1_data.py
```

### Executando testes com output detalhado

```bash
pytest tests/ -v
```

## Estrutura dos Testes

- `test_message_processor.py` - Testa lógica de processamento de comandos
- `test_gemini_client.py` - Testa integração com API Gemini
- `test_f1_data.py` - Testa funções de dados F1 (FastF1)

## Notas Importantes

1. **Testes de FastF1**: Os testes que fazem download de dados reais estão comentados por padrão, pois podem demorar muito. Descomente-os se quiser testá-los.

2. **API Key**: Certifique-se de que a chave da API Gemini está configurada no arquivo `.env` antes de executar os testes.

3. **Cache**: Os testes podem criar arquivos de cache. Use `limpar cache` para removê-los.

## Cobertura de Testes

Os testes cobrem:
- ✅ Processamento de comandos
- ✅ Validação de parâmetros
- ✅ Detecção de perguntas F1
- ✅ Histórico de conversação
- ✅ Limpeza de cache
- ⚠️ Funções do FastF1 (parcialmente - requerem internet)
