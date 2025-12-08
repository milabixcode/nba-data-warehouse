I# Projeto Final da Disciplina de Bancos de Dados Não Convencionais

## Tema escolhido: Dados do NBA

Foi decidido fazer um trabalho que engloba ETL e Data Warehouse a partir de uma base de dados com informações do NBA. Essa base foi obtida a partir do site kaggle: <https://www.kaggle.com/datasets/wyattowalsh/basketball>

Um resumo sobre a base original se encontra em [NBA.md](./NBA.md).

Uma explicação de como está estruturado o Data Warehouse se encontra em [DW.md](./DW.md).

Uma explicação de como foi feito o ETL se encontra em [ETL.md](./ETL.md).

Um glossário com termos e definições utilizados no projeto se encontra em [glossario.md](./glossario.md).

## Como usar

### Pré-requisitos

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) instalado
- Credenciais do Google Cloud Platform configuradas para acesso ao BigQuery
- Arquivos CSV na pasta `database/csv/`

### Configuração do BigQuery

Antes de executar o ETL, é necessário ajustar o projeto do BigQuery no arquivo de configuração.

#### Ajustar configurações no arquivo `etl/config.py`

Edite o arquivo `etl/config.py` e ajuste as seguintes variáveis conforme o seu projeto:

```python
# ============================================================================
# CONFIGURAÇÕES DO BIGQUERY
# ============================================================================

PROJECT_ID = "seu-projeto-id-aqui"  # ID do seu projeto no Google Cloud
DATASET_ID = "nba_dw"                # Nome do dataset (pode manter ou alterar)
LOCATION = "US"                      # Região do BigQuery (US, EU, etc.)
```

**Como encontrar o PROJECT_ID:**
- No [Google Cloud Console](https://console.cloud.google.com/), o PROJECT_ID aparece no topo da página ao lado do nome do projeto
- Ou vá em **IAM & Admin** > **Settings** e copie o **Project ID**

**Exemplo:**
Se o seu projeto se chama "Meu Projeto NBA" e o ID é "meu-projeto-nba-123456", altere:
```python
PROJECT_ID = "meu-projeto-nba-123456"
```

**Nota:** O `DATASET_ID` será criado automaticamente se não existir. A `LOCATION` deve corresponder à região onde você deseja armazenar os dados (padrão: "US").

### Comandos Make

O projeto inclui um Makefile com comandos úteis para gerenciar o Data Warehouse:

#### Criar schemas do Data Warehouse

Para criar as tabelas no BigQuery (apenas estrutura, sem dados):

```bash
make criar-dw
```

Este comando cria todas as tabelas dimensionais e a tabela fato no BigQuery conforme definido em `criar_schemas_dw.py`.

#### Executar ETL

Para executar o processo completo de ETL (extração, transformação e carga):

```bash
make rodar-etl
```

Este comando:
1. Extrai dados dos arquivos CSV
2. Transforma os dados conforme o modelo Star Schema
3. Carrega os dados no BigQuery (com truncate por padrão)

**Nota:** O ETL trunca as tabelas antes de inserir os dados (full load). Para executar em modo append, use diretamente:
```bash
uv run python -m etl.main --append
```

#### Ver ajuda

Para ver todos os comandos disponíveis:

```bash
make help
```

### Fluxo recomendado

1. **Primeira vez:**
   ```bash
   make criar-dw    # Cria as tabelas no BigQuery
   make rodar-etl    # Popula as tabelas com dados
   ```

2. **Atualizações subsequentes:**
   ```bash
   make rodar-etl    # Reexecuta o ETL (trunca e recarrega tudo)
   ```

### Visualizar tabelas no BigQuery

Após popular as tabelas com dados, você pode visualizá-las no BigQuery:

#### Console Web do BigQuery

1. Acesse o [Console do BigQuery](https://console.cloud.google.com/bigquery)
2. No painel esquerdo, navegue até o projeto configurado no `etl/config.py` (variável `PROJECT_ID`)
3. Expanda o dataset configurado no `etl/config.py` (variável `DATASET_ID`, padrão: `nba_dw`)
4. Você verá todas as tabelas criadas:
   - **Tabelas dimensionais:**
     - `dim_data`
     - `dim_jogador`
     - `dim_time`
     - `dim_tipo_jogo`
   - **Tabela fato:**
     - `fato_jogo`
5. Clique em qualquer tabela para visualizar:
   - **Aba "Schema"**: Estrutura da tabela (colunas, tipos, descrições)
   - **Aba "Preview"**: Visualização dos primeiros registros
   - **Aba "Details"**: Informações sobre a tabela (número de linhas, tamanho, etc.)

## Autor

Este projeto foi desenvolvido por **Camila Vieira Ferrari Correia** como trabalho final da disciplina de Bancos de Dados Não Convencionais.