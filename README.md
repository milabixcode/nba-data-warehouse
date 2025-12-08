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

## Autor

Este projeto foi desenvolvido por **Camila Vieira Ferrari Correia** como trabalho final da disciplina de Bancos de Dados Não Convencionais.