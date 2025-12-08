"""Módulo de carga de dados no BigQuery.

Este módulo contém funções para carregar dados transformados no Google BigQuery.
"""

import pandas as pd
import polars as pl
from google.cloud import bigquery

from etl.config import DATASET_ID, PROJECT_ID
from etl.utils import setup_logger

logger = setup_logger("etl.load")


def converter_polars_para_pandas(df_polars: pl.DataFrame) -> pd.DataFrame:
    """Converte um DataFrame Polars para pandas (necessário para BigQuery).

    Args:
        df_polars: DataFrame Polars

    Returns:
        DataFrame pandas

    """
    return df_polars.to_pandas()


def truncar_tabela(client: bigquery.Client, table_id: str) -> bool:
    """Trunca uma tabela no BigQuery (remove todos os registros).

    Args:
        client: Cliente BigQuery
        table_id: ID completo da tabela (project.dataset.table)

    Returns:
        True se sucesso, False caso contrário

    """
    try:
        logger.info(f"Truncando tabela: {table_id}")
        query = f"TRUNCATE TABLE `{table_id}`"
        job = client.query(query)
        job.result()  # Aguardar conclusão
        logger.info(f"Tabela {table_id} truncada com sucesso")
        return True
    except Exception as e:
        logger.error(f"Erro ao truncar tabela {table_id}: {e}")
        return False


def carregar_dataframe(
    client: bigquery.Client,
    df: pl.DataFrame,
    table_id: str,
    truncate: bool = True,
    write_disposition: str = "WRITE_TRUNCATE",
) -> bool:
    """Carrega um DataFrame Polars no BigQuery.

    Args:
        client: Cliente BigQuery
        df: DataFrame Polars a carregar
        table_id: ID completo da tabela (project.dataset.table)
        truncate: Se True, trunca a tabela antes de inserir
        write_disposition: Modo de escrita ("WRITE_TRUNCATE", "WRITE_APPEND", "WRITE_EMPTY")

    Returns:
        True se sucesso, False caso contrário

    """
    try:
        if len(df) == 0:
            logger.warning(f"DataFrame vazio para {table_id}, pulando carga")
            return True

        logger.info(f"Carregando {len(df)} registros em {table_id}...")

        if truncate and write_disposition == "WRITE_TRUNCATE":
            if not truncar_tabela(client, table_id):
                logger.warning(
                    f"Não foi possível truncar {table_id}, tentando carga direta",
                )

        df_pandas = converter_polars_para_pandas(df)
        
        colunas_id = [
            "jogo_id", "data_id", "time_mandante_id", "time_visitante_id",
            "temporada_id", "tipo_jogo_id", "jogador_id", "time_id",
            "temporada_id", "tipo_jogo_id",
        ]
        for col in colunas_id:
            if col in df_pandas.columns:
                df_pandas[col] = df_pandas[col].astype("Int64")

        job_config = bigquery.LoadJobConfig(
            write_disposition=write_disposition,
            autodetect=False,
        )

        job = client.load_table_from_dataframe(
            df_pandas, table_id, job_config=job_config,
        )

        job.result()

        logger.info(f"✓ {len(df)} registros carregados em {table_id}")
        return True

    except Exception as e:
        logger.error(f"Erro ao carregar dados em {table_id}: {e}")
        return False


def carregar_dimensao(
    client: bigquery.Client, df: pl.DataFrame, nome_tabela: str, truncate: bool = True,
) -> bool:
    """Carrega uma dimensão no BigQuery.

    Args:
        client: Cliente BigQuery
        df: DataFrame Polars da dimensão
        nome_tabela: Nome da tabela (sem project.dataset)
        truncate: Se True, trunca antes de inserir

    Returns:
        True se sucesso, False caso contrário

    """
    table_id = f"{PROJECT_ID}.{DATASET_ID}.{nome_tabela}"
    return carregar_dataframe(client, df, table_id, truncate=truncate)


def carregar_fato(
    client: bigquery.Client,
    df: pl.DataFrame,
    nome_tabela: str = "fato_jogos",
    truncate: bool = True,
) -> bool:
    """Carrega a tabela fato no BigQuery.

    Args:
        client: Cliente BigQuery
        df: DataFrame Polars da tabela fato
        nome_tabela: Nome da tabela (padrão: "fato_jogos")
        truncate: Se True, trunca antes de inserir

    Returns:
        True se sucesso, False caso contrário

    """
    table_id = f"{PROJECT_ID}.{DATASET_ID}.{nome_tabela}"
    return carregar_dataframe(client, df, table_id, truncate=truncate)


def validar_integridade_referencial(
    client: bigquery.Client, tabela_fato: str = "fato_jogos",
) -> bool:
    """Valida a integridade referencial da tabela fato.

    Verifica se todas as chaves estrangeiras referenciam registros existentes
    nas dimensões.

    Args:
        client: Cliente BigQuery
        tabela_fato: Nome da tabela fato

    Returns:
        True se integridade OK, False caso contrário

    """
    try:
        logger.info("Validando integridade referencial...")

        table_id = f"{PROJECT_ID}.{DATASET_ID}.{tabela_fato}"

        queries = [
            f"""
            SELECT COUNT(*) as invalidos
            FROM `{table_id}` f
            LEFT JOIN `{PROJECT_ID}.{DATASET_ID}.dim_tempo` d ON f.data_id = d.data_id
            WHERE f.data_id IS NOT NULL AND d.data_id IS NULL
            """,
            f"""
            SELECT COUNT(*) as invalidos
            FROM `{table_id}` f
            LEFT JOIN `{PROJECT_ID}.{DATASET_ID}.dim_time` d ON f.time_mandante_id = d.time_id
            WHERE f.time_mandante_id IS NOT NULL AND d.time_id IS NULL
            """,
            f"""
            SELECT COUNT(*) as invalidos
            FROM `{table_id}` f
            LEFT JOIN `{PROJECT_ID}.{DATASET_ID}.dim_time` d ON f.time_visitante_id = d.time_id
            WHERE f.time_visitante_id IS NOT NULL AND d.time_id IS NULL
            """,
            f"""
            SELECT COUNT(*) as invalidos
            FROM `{table_id}` f
            LEFT JOIN `{PROJECT_ID}.{DATASET_ID}.dim_temporada` d ON f.temporada_id = d.temporada_id
            WHERE f.temporada_id IS NOT NULL AND d.temporada_id IS NULL
            """,
            f"""
            SELECT COUNT(*) as invalidos
            FROM `{table_id}` f
            LEFT JOIN `{PROJECT_ID}.{DATASET_ID}.dim_tipo_jogo` d ON f.tipo_jogo_id = d.tipo_jogo_id
            WHERE f.tipo_jogo_id IS NOT NULL AND d.tipo_jogo_id IS NULL
            """,
        ]

        total_invalidos = 0
        for i, query in enumerate(queries, 1):
            try:
                result = client.query(query).result()
                for row in result:
                    invalidos = row.invalidos
                    if invalidos > 0:
                        logger.warning(
                            f"Encontrados {invalidos} registros com chave estrangeira inválida (query {i})",
                        )
                        total_invalidos += invalidos
            except Exception as e:
                logger.warning(f"Erro ao executar query de validação {i}: {e}")

        if total_invalidos == 0:
            logger.info("✓ Integridade referencial validada com sucesso")
            return True
        logger.warning(
            f"⚠ Encontrados {total_invalidos} registros com integridade referencial inválida",
        )
        return False

    except Exception as e:
        logger.error(f"Erro ao validar integridade referencial: {e}")
        return False


def obter_contagem_registros(client: bigquery.Client, nome_tabela: str) -> int:
    """Obtém a contagem de registros em uma tabela.

    Args:
        client: Cliente BigQuery
        nome_tabela: Nome da tabela

    Returns:
        Número de registros

    """
    try:
        table_id = f"{PROJECT_ID}.{DATASET_ID}.{nome_tabela}"
        query = f"SELECT COUNT(*) as total FROM `{table_id}`"
        result = client.query(query).result()
        for row in result:
            return row.total
        return 0
    except Exception as e:
        logger.error(f"Erro ao obter contagem de {nome_tabela}: {e}")
        return 0
