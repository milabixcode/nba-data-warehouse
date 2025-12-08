# ETL para Data Warehouse NBA

Este módulo contém o processo completo de ETL (Extract, Transform, Load) para popular o Data Warehouse da NBA no Google BigQuery.

## Estrutura

```
etl/
├── __init__.py          # Inicialização do módulo
├── config.py            # Configurações (BigQuery, paths, etc.)
├── extract.py           # Extração de dados dos CSVs
├── transform.py         # Transformação dos dados
├── load.py              # Carga no BigQuery
├── utils.py             # Funções utilitárias
└── main.py              # Orquestrador principal
```

## Pré-requisitos

1. **Google Cloud Platform**: Projeto configurado com BigQuery habilitado
2. **Autenticação**: Credenciais do GCP configuradas (via `gcloud auth application-default login` ou variável de ambiente `GOOGLE_APPLICATION_CREDENTIALS`)
3. **Dependências**: Instalar usando `uv`

## Instalação

```bash
# Instalar dependências com uv
uv sync

# Ou instalar manualmente
uv pip install -e .
```

## Uso

### Executar ETL completo (Full Load)

```bash
# Executar ETL com truncate (padrão)
python -m etl.main

# Ou explicitamente
python -m etl.main --truncate
```

### Executar ETL em modo Append

```bash
python -m etl.main --append
```

### Executar via script Python

```python
from etl.main import executar_etl

# Executar ETL
sucesso = executar_etl(truncate=True)

if sucesso:
    print("ETL executado com sucesso!")
else:
    print("Erro ao executar ETL")
```

## Ordem de Execução

O ETL executa as seguintes etapas na ordem:

1. **Inicialização**: Conecta ao BigQuery e valida dataset
2. **Extração**: Carrega todos os CSVs necessários
3. **Transformação de Dimensões**:
   - `dim_tipo_jogo` (sem dependências)
   - `dim_tempo` (sem dependências)
   - `dim_time` (depende de team.csv)
   - `dim_temporada` (depende de game.csv)
   - `dim_jogador` (depende de player.csv)
4. **Carga de Dimensões**: Carrega todas as dimensões no BigQuery
5. **Transformação da Tabela Fato**: Consolida dados de múltiplos CSVs
6. **Carga da Tabela Fato**: Carrega `fato_jogos` no BigQuery
7. **Validação**: Valida integridade referencial

## Configuração

Edite `etl/config.py` para ajustar:

- `PROJECT_ID`: ID do projeto GCP
- `DATASET_ID`: Nome do dataset no BigQuery
- `LOCATION`: Localização do dataset
- `CSV_PATHS`: Caminhos dos arquivos CSV

## Logs

O processo ETL gera logs detalhados de todas as operações:

- Informações sobre arquivos carregados
- Contagem de registros transformados
- Status de cada carga no BigQuery
- Validações de integridade referencial
- Relatório final com resumo

## Tratamento de Erros

O ETL possui tratamento de erros em todas as etapas:

- Validação de arquivos CSV existentes
- Validação de conexão com BigQuery
- Tratamento de erros de transformação
- Validação de integridade referencial após carga

## Notas

- O processo é **idempotente**: pode ser executado múltiplas vezes
- Por padrão, as tabelas são **truncadas** antes da carga (full load)
- Use `--append` para adicionar dados sem truncar
- A validação de integridade referencial verifica todas as chaves estrangeiras

