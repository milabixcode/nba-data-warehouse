# ETL - Processo de Extração, Transformação e Carga

## Visão Geral

Este documento descreve o processo de ETL implementado para alimentar o Data Warehouse da NBA no Google BigQuery.

## Arquitetura

O processo ETL foi implementado em Python usando:
- **Polars**: Para manipulação eficiente de dados
- **Google Cloud BigQuery**: Como destino dos dados
- **uv**: Para gerenciamento de dependências

## Estrutura do Módulo ETL

O módulo ETL está localizado em `etl/` e contém:

- `config.py`: Configurações do BigQuery, caminhos dos CSVs e constantes
- `extract.py`: Funções para extrair dados dos arquivos CSV
- `transform.py`: Funções para transformar dados conforme o modelo Star Schema
- `load.py`: Funções para carregar dados no BigQuery
- `utils.py`: Funções utilitárias (validação, logging, formatação)
- `main.py`: Orquestrador principal do processo ETL

## Fluxo de Execução

### 1. Extração (Extract)

- Lê todos os arquivos CSV necessários usando Polars
- Valida existência dos arquivos
- Cache de DataFrames em memória para otimização

**Arquivos CSV utilizados:**
- `game.csv`: Dados principais dos jogos
- `game_info.csv`: Informações adicionais (público, horário)
- `game_summary.csv`: Resumo dos jogos
- `other_stats.csv`: Estatísticas avançadas
- `team.csv`: Informações dos times
- `player.csv`: Informações básicas dos jogadores
- `common_player_info.csv`: Informações detalhadas dos jogadores
- `draft_history.csv`: Histórico de draft

### 2. Transformação (Transform)

As transformações seguem a ordem de dependências:

#### Dimensões Base (sem dependências)

1. **dim_tipo_jogo**
   - Extrai valores únicos de `season_type` de `game.csv`
   - Normaliza variações (ex: "All Star" → "All-Star", "Pre Season" → "Pre-Season")
   - Mapeia para tipos: "Regular Season", "Playoffs", "All-Star", "Pre-Season"

2. **dim_tempo**
   - Gera todas as datas do período (1946-11-01 a 2023-06-12)
   - Calcula atributos hierárquicos: ano, mês, trimestre, dia da semana, etc.
   - Calcula temporada NBA e mês da temporada

#### Dimensões Dependentes

3. **dim_time**
   - Extrai dados de `team.csv`
   - Inclui informações básicas: nome, cidade, estado, abreviação

4. **dim_temporada**
   - Extrai temporadas únicas de `game.csv`
   - Calcula datas de início e fim baseado nos jogos
   - Calcula datas de início e fim dos playoffs filtrando jogos de tipo "Playoffs"
   - Conta número de jogos regulares e de playoffs por temporada

5. **dim_jogador**
   - Consolida dados de `player.csv`, `common_player_info.csv` e `draft_history.csv`
   - Inclui informações de draft e características físicas
   - Converte altura de formato pés-polegadas (ex: "6-10") para metros
   - Inclui `time_atual_id` a partir de `common_player_info.csv`

#### Tabela Fato

6. **fato_jogos**
   - Consolida dados de múltiplos CSVs:
     - `game.csv`: Estatísticas principais
     - `game_info.csv`: Público
     - `other_stats.csv`: Estatísticas avançadas
   - Faz lookup nas dimensões para obter chaves estrangeiras:
     - `data_id` → `dim_tempo`
     - `time_mandante_id`, `time_visitante_id` → `dim_time`
     - `temporada_id` → `dim_temporada`
     - `tipo_jogo_id` → `dim_tipo_jogo`

### 3. Carga (Load)

- Carrega dimensões na ordem de dependência
- Carrega tabela fato após todas as dimensões
- Converte DataFrames Polars para pandas (necessário para BigQuery)
- Trunca tabelas antes de inserir (full load) ou adiciona (append)
- Valida integridade referencial após carga

## Execução

### Pré-requisitos

1. Projeto GCP configurado com BigQuery habilitado
2. Credenciais do GCP configuradas
3. Tabelas do DW criadas (executar `criar_schemas_dw.py` primeiro)

### Instalação de Dependências

```bash
# Usando uv
uv sync

# Ou manualmente
uv pip install polars pandas google-cloud-bigquery python-dateutil
```

### Executar ETL

```bash
# Full load (trunca tabelas antes de inserir)
python -m etl.main

# Modo append (adiciona sem truncar)
python -m etl.main --append
```

## Características

- **Modular**: Cada etapa em módulos separados
- **Reutilizável**: Funções genéricas para diferentes tabelas
- **Robusto**: Validações e tratamento de erros em cada etapa
- **Logging**: Registro detalhado de todas as operações
- **Idempotente**: Pode ser executado múltiplas vezes
- **Performance**: Uso de Polars para processamento rápido

## Validações

O processo ETL inclui validações:

1. **Validação de Arquivos**: Verifica existência dos CSVs
2. **Validação de Dados**: Converte tipos e trata valores NULL
3. **Validação de Integridade Referencial**: Verifica chaves estrangeiras após carga
4. **Validação de Conexão**: Verifica acesso ao BigQuery

## Tratamento de Dados

- Conversão de tipos (INTEGER, FLOAT, DATE, STRING)
- Tratamento de valores NULL conforme documentação
- Normalização de strings (trim, uppercase onde necessário)
- Cálculo de campos derivados (data_id como YYYYMMDD)
- Validação de chaves estrangeiras antes da carga

## Logs e Relatórios

O processo gera logs detalhados incluindo:

- Arquivos carregados e contagem de registros
- Status de cada transformação
- Status de cada carga no BigQuery
- Validações de integridade referencial
- Relatório final com resumo de registros carregados

## Troubleshooting

### Erro: Dataset não encontrado
**Solução**: Execute primeiro `criar_schemas_dw.py` para criar as tabelas

### Erro: Credenciais não encontradas
**Solução**: Configure as credenciais do GCP:
```bash
gcloud auth application-default login
```

### Erro: Arquivo CSV não encontrado
**Solução**: Verifique se os arquivos CSV estão em `database/csv/`

### Erro: Integridade referencial inválida
**Solução**: Verifique se todas as dimensões foram carregadas corretamente antes da tabela fato
