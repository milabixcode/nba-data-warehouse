"""Módulo de extração de dados.

Este módulo contém funções para extrair dados dos arquivos CSV usando Polars.
"""


import polars as pl

from etl.config import CSV_PATHS
from etl.utils import setup_logger

logger = setup_logger("etl.extract")

_dataframe_cache: dict[str, pl.DataFrame] = {}


def ler_csv(
    nome_arquivo: str,
    recarregar: bool = False,
    encoding: str = "utf-8",
    separador: str = ",",
) -> pl.DataFrame | None:
    """Lê um arquivo CSV usando Polars.

    Args:
        nome_arquivo: Nome do arquivo (chave em CSV_PATHS)
        recarregar: Se True, força recarregamento mesmo se já estiver em cache
        encoding: Encoding do arquivo
        separador: Separador do CSV

    Returns:
        DataFrame Polars ou None se houver erro

    """
    if not recarregar and nome_arquivo in _dataframe_cache:
        logger.debug(f"Retornando {nome_arquivo} do cache")
        return _dataframe_cache[nome_arquivo]

    if nome_arquivo not in CSV_PATHS:
        logger.error(f"Arquivo '{nome_arquivo}' não encontrado em CSV_PATHS")
        return None

    caminho = CSV_PATHS[nome_arquivo]

    if not caminho.exists():
        logger.error(f"Arquivo não encontrado: {caminho}")
        return None

    try:
        logger.info(f"Lendo arquivo CSV: {caminho}")

        df = pl.read_csv(
            caminho,
            encoding=encoding,
            separator=separador,
            try_parse_dates=True,
            null_values=["", "NULL", "null", "None"],
        )

        logger.info(f"Arquivo {nome_arquivo} lido com sucesso. Linhas: {len(df)}")

        _dataframe_cache[nome_arquivo] = df

        return df

    except Exception as e:
        logger.error(f"Erro ao ler arquivo {nome_arquivo}: {e}")
        return None


def extrair_todos_csvs() -> dict[str, pl.DataFrame]:
    """Extrai todos os arquivos CSV necessários.

    Returns:
        Dicionário com nome do arquivo como chave e DataFrame como valor

    """
    logger.info("Iniciando extração de todos os CSVs...")

    dataframes = {}

    for nome_arquivo in CSV_PATHS.keys():
        df = ler_csv(nome_arquivo)
        if df is not None:
            dataframes[nome_arquivo] = df
        else:
            logger.warning(f"Não foi possível carregar {nome_arquivo}")

    logger.info(f"Extração concluída. {len(dataframes)} arquivos carregados.")

    return dataframes


def limpar_cache():
    """Limpa o cache de DataFrames."""
    global _dataframe_cache
    _dataframe_cache.clear()
    logger.debug("Cache de DataFrames limpo")


def obter_dataframe(nome_arquivo: str) -> pl.DataFrame | None:
    """Obtém um DataFrame do cache ou carrega se necessário.

    Args:
        nome_arquivo: Nome do arquivo

    Returns:
        DataFrame ou None

    """
    return ler_csv(nome_arquivo, recarregar=False)
