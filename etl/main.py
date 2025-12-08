"""Orquestrador principal do processo ETL.

Este módulo coordena todas as etapas do ETL: extração, transformação e carga.
"""

import sys

from google.cloud import bigquery
from google.cloud.exceptions import NotFound

from etl.config import DATASET_ID, PROJECT_ID
from etl.extract import extrair_todos_csvs
from etl.load import (
    carregar_dimensao,
    carregar_fato,
    obter_contagem_registros,
    validar_integridade_referencial,
)
from etl.transform import (
    transform_dim_jogador,
    transform_dim_tempo,
    transform_dim_temporada,
    transform_dim_time,
    transform_dim_tipo_jogo,
    transform_fato_jogos,
)
from etl.utils import setup_logger

logger = setup_logger("etl.main")


def executar_etl(truncate: bool = True) -> bool:
    """Executa o processo ETL completo.

    Args:
        truncate: Se True, trunca as tabelas antes de inserir (full load)

    Returns:
        True se sucesso, False caso contrário

    """
    logger.info("=" * 70)
    logger.info("Iniciando processo ETL para Data Warehouse NBA")
    logger.info("=" * 70)
    logger.info(f"Projeto: {PROJECT_ID}")
    logger.info(f"Dataset: {DATASET_ID}")
    logger.info(f"Modo: {'Full Load (truncate)' if truncate else 'Append'}")
    logger.info("")

    try:
        # Inicializar cliente BigQuery
        logger.info("[1/6] Inicializando cliente BigQuery...")
        client = bigquery.Client(project=PROJECT_ID)

        # Verificar se dataset existe
        dataset_ref = client.dataset(DATASET_ID)
        try:
            client.get_dataset(dataset_ref)
            logger.info(f"✓ Dataset '{DATASET_ID}' encontrado")
        except NotFound:
            logger.error(f"✗ Dataset '{DATASET_ID}' não encontrado!")
            logger.error(
                "Execute primeiro o script criar_schemas_dw.py para criar as tabelas",
            )
            return False

        # Extrair dados
        logger.info("\n[2/6] Extraindo dados dos CSVs...")
        dataframes = extrair_todos_csvs()

        if not dataframes:
            logger.error("✗ Nenhum arquivo CSV foi carregado com sucesso")
            return False

        logger.info(f"✓ {len(dataframes)} arquivos CSV carregados")

        # Transformar dimensões (ordem de dependência)
        logger.info("\n[3/6] Transformando dimensões...")

        # dim_tipo_jogo (sem dependências)
        logger.info("  Transformando dim_tipo_jogo...")
        if "game" not in dataframes:
            logger.error("✗ Arquivo 'game' não encontrado")
            return False
        df_dim_tipo_jogo = transform_dim_tipo_jogo(dataframes["game"])
        logger.info(f"  ✓ dim_tipo_jogo: {len(df_dim_tipo_jogo)} registros")

        # dim_tempo (sem dependências)
        logger.info("  Transformando dim_tempo...")
        df_dim_tempo = transform_dim_tempo()
        logger.info(f"  ✓ dim_tempo: {len(df_dim_tempo)} registros")

        # dim_time
        logger.info("  Transformando dim_time...")
        if "team" not in dataframes:
            logger.error("✗ Arquivo 'team' não encontrado")
            return False
        df_dim_time = transform_dim_time(dataframes["team"])
        logger.info(f"  ✓ dim_time: {len(df_dim_time)} registros")

        # dim_temporada
        logger.info("  Transformando dim_temporada...")
        df_dim_temporada = transform_dim_temporada(
            dataframes["game"], dataframes.get("game_summary"),
        )
        logger.info(f"  ✓ dim_temporada: {len(df_dim_temporada)} registros")

        # dim_jogador
        logger.info("  Transformando dim_jogador...")
        if "player" not in dataframes:
            logger.error("✗ Arquivo 'player' não encontrado")
            return False
        df_dim_jogador = transform_dim_jogador(
            dataframes["player"],
            dataframes.get("common_player_info"),
            dataframes.get("draft_history"),
        )
        logger.info(f"  ✓ dim_jogador: {len(df_dim_jogador)} registros")

        # Carregar dimensões
        logger.info("\n[4/6] Carregando dimensões no BigQuery...")

        dimensoes = [
            ("dim_tipo_jogo", df_dim_tipo_jogo),
            ("dim_tempo", df_dim_tempo),
            ("dim_time", df_dim_time),
            ("dim_temporada", df_dim_temporada),
            ("dim_jogador", df_dim_jogador),
        ]

        dimensoes_carregadas = 0
        for nome, df in dimensoes:
            logger.info(f"  Carregando {nome}...")
            if carregar_dimensao(client, df, nome, truncate=truncate):
                dimensoes_carregadas += 1
                contagem = obter_contagem_registros(client, nome)
                logger.info(f"  ✓ {nome} carregado: {contagem} registros")
            else:
                logger.error(f"  ✗ Falha ao carregar {nome}")
                return False

        if dimensoes_carregadas != len(dimensoes):
            logger.error(
                f"✗ Apenas {dimensoes_carregadas}/{len(dimensoes)} dimensões foram carregadas",
            )
            return False

        # Transformar tabela fato
        logger.info("\n[5/6] Transformando tabela fato...")
        df_fato_jogos = transform_fato_jogos(
            dataframes["game"],
            dataframes.get("game_info"),
            dataframes.get("game_summary"),
            dataframes.get("other_stats"),
            df_dim_tempo,
            df_dim_time,
            df_dim_temporada,
            df_dim_tipo_jogo,
        )
        logger.info(f"  ✓ fato_jogos transformado: {len(df_fato_jogos)} registros")

        # Carregar tabela fato
        logger.info("\n[6/6] Carregando tabela fato no BigQuery...")
        if carregar_fato(client, df_fato_jogos, "fato_jogos", truncate=truncate):
            contagem = obter_contagem_registros(client, "fato_jogos")
            logger.info(f"  ✓ fato_jogos carregado: {contagem} registros")
        else:
            logger.error("  ✗ Falha ao carregar fato_jogos")
            return False

        # Validar integridade referencial
        logger.info("\n[Validação] Validando integridade referencial...")
        if not validar_integridade_referencial(client, "fato_jogos"):
            logger.warning(
                "⚠ Alguns problemas de integridade referencial foram encontrados",
            )
        else:
            logger.info("✓ Integridade referencial validada")

        # Relatório final
        logger.info("\n" + "=" * 70)
        logger.info("ETL CONCLUÍDO COM SUCESSO")
        logger.info("=" * 70)
        logger.info("\nResumo de registros carregados:")
        for nome, _ in dimensoes:
            contagem = obter_contagem_registros(client, nome)
            logger.info(f"  {nome}: {contagem:,} registros")
        contagem_fato = obter_contagem_registros(client, "fato_jogos")
        logger.info(f"  fato_jogos: {contagem_fato:,} registros")
        logger.info(f"\nDataset: {PROJECT_ID}.{DATASET_ID}")
        logger.info("=" * 70)

        return True

    except Exception as e:
        logger.error(f"\n✗ ERRO CRÍTICO no processo ETL: {e}", exc_info=True)
        return False


def main():
    """Função principal."""
    import argparse

    parser = argparse.ArgumentParser(description="Processo ETL para Data Warehouse NBA")
    parser.add_argument(
        "--append",
        action="store_true",
        help="Modo append (não trunca tabelas antes de inserir)",
    )

    args = parser.parse_args()

    truncate = not args.append

    sucesso = executar_etl(truncate=truncate)

    sys.exit(0 if sucesso else 1)


if __name__ == "__main__":
    main()
