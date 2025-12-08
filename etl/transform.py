"""Módulo de transformação de dados.

Este módulo contém funções para transformar dados extraídos dos CSVs
no formato necessário para carregar no Data Warehouse.
"""

from datetime import timedelta

import polars as pl

from etl.config import (
    DATA_FIM,
    DATA_INICIO,
    DIAS_SEMANA,
    MESES,
    TIPO_JOGO_MAP,
)
from etl.utils import (
    converter_altura_pes_polegadas_para_metros,
    converter_para_bool,
    converter_para_float,
    converter_para_int,
    extrair_ano_temporada,
    formatar_data_id,
    normalizar_season_type,
    normalizar_string,
    obter_mes_temporada,
    obter_temporada_nba,
    parsear_data,
    setup_logger,
)

logger = setup_logger("etl.transform")


def transform_dim_tipo_jogo(df_game: pl.DataFrame) -> pl.DataFrame:
    """Transforma dados para criar a dimensão dim_tipo_jogo.

    Args:
        df_game: DataFrame com dados de game.csv

    Returns:
        DataFrame com a estrutura de dim_tipo_jogo

    """
    logger.info("Transformando dim_tipo_jogo...")

    try:
        tipos_unicos = df_game.select("season_type").unique().sort("season_type")

        dados = []
        tipo_jogo_id = 1

        tipos_normalizados = {}
        for row in tipos_unicos.iter_rows(named=True):
            season_type = row["season_type"]
            if season_type:
                tipo_normalizado = normalizar_season_type(season_type)
                if tipo_normalizado and tipo_normalizado not in tipos_normalizados:
                    tipos_normalizados[tipo_normalizado] = season_type

        for tipo_normalizado, tipo_original in sorted(tipos_normalizados.items()):
            if tipo_normalizado in TIPO_JOGO_MAP:
                mapeamento = TIPO_JOGO_MAP[tipo_normalizado]
                dados.append(
                    {
                        "tipo_jogo_id": tipo_jogo_id,
                        "tipo": mapeamento["tipo"],
                        "ordem": mapeamento["ordem"],
                    },
                )
                tipo_jogo_id += 1
            else:
                dados.append(
                    {
                        "tipo_jogo_id": tipo_jogo_id,
                        "tipo": tipo_normalizado or "Unknown",
                        "ordem": tipo_jogo_id,
                    },
                )
                tipo_jogo_id += 1

        df_dim = pl.DataFrame(dados)

        logger.info(f"dim_tipo_jogo transformado: {len(df_dim)} registros")
        return df_dim

    except Exception as e:
        logger.error(f"Erro ao transformar dim_tipo_jogo: {e}")
        raise


def transform_dim_tempo() -> pl.DataFrame:
    """Transforma dados para criar a dimensão dim_tempo.

    Gera todas as datas do período especificado com atributos hierárquicos.

    Returns:
        DataFrame com a estrutura de dim_tempo

    """
    logger.info("Transformando dim_tempo...")

    try:
        data_inicio = parsear_data(DATA_INICIO)
        data_fim = parsear_data(DATA_FIM)

        if not data_inicio or not data_fim:
            raise ValueError(f"Datas inválidas: {DATA_INICIO} ou {DATA_FIM}")

        dados = []
        data_atual = data_inicio

        while data_atual <= data_fim:
            ano = data_atual.year
            mes = data_atual.month
            dia = data_atual.day
            trimestre = (mes - 1) // 3 + 1
            dia_semana = data_atual.weekday() + 1

            dados.append(
                {
                    "data_id": formatar_data_id(data_atual),
                    "data_completa": data_atual,
                    "ano": ano,
                    "mes": mes,
                    "dia": dia,
                    "trimestre": trimestre,
                    "dia_semana": dia_semana,
                    "nome_dia_semana": DIAS_SEMANA.get(dia_semana, ""),
                    "nome_mes": MESES.get(mes, ""),
                    "trimestre_nome": f"Q{trimestre}",
                    "eh_fim_semana": dia_semana >= 6,
                    "temporada_nba": obter_temporada_nba(data_atual),
                    "mes_temporada": obter_mes_temporada(data_atual),
                },
            )

            data_atual += timedelta(days=1)

        df_dim = pl.DataFrame(dados)

        logger.info(f"dim_tempo transformado: {len(df_dim)} registros")
        return df_dim

    except Exception as e:
        logger.error(f"Erro ao transformar dim_tempo: {e}")
        raise


def transform_dim_time(df_team: pl.DataFrame) -> pl.DataFrame:
    """Transforma dados para criar a dimensão dim_time.

    Args:
        df_team: DataFrame com dados de team.csv

    Returns:
        DataFrame com a estrutura de dim_time

    """
    logger.info("Transformando dim_time...")

    try:
        df_dim = df_team.select(
            [
                pl.col("id").alias("time_id"),
                pl.col("full_name").alias("nome_completo"),
                pl.col("abbreviation").alias("abreviacao"),
                pl.col("nickname").alias("apelido"),
                pl.col("city").alias("cidade"),
                pl.col("state").alias("estado"),
            ],
        )

        df_dim = df_dim.with_columns(
            [
                pl.col("nome_completo").map_elements(
                    normalizar_string, return_dtype=pl.Utf8,
                ),
                pl.col("abreviacao").map_elements(
                    normalizar_string, return_dtype=pl.Utf8,
                ),
                pl.col("apelido").map_elements(normalizar_string, return_dtype=pl.Utf8),
                pl.col("cidade").map_elements(normalizar_string, return_dtype=pl.Utf8),
                pl.col("estado").map_elements(normalizar_string, return_dtype=pl.Utf8),
            ],
        )

        logger.info(f"dim_time transformado: {len(df_dim)} registros")
        return df_dim

    except Exception as e:
        logger.error(f"Erro ao transformar dim_time: {e}")
        raise


def transform_dim_temporada(
    df_game: pl.DataFrame, df_game_summary: pl.DataFrame | None = None,
) -> pl.DataFrame:
    """Transforma dados para criar a dimensão dim_temporada.

    Args:
        df_game: DataFrame com dados de game.csv
        df_game_summary: DataFrame opcional com dados de game_summary.csv

    Returns:
        DataFrame com a estrutura de dim_temporada

    """
    logger.info("Transformando dim_temporada...")

    try:
        df_game_com_ano = df_game.with_columns(
            pl.col("season_id").map_elements(extrair_ano_temporada, return_dtype=pl.Int64).alias("ano_temporada")
        )
        
        df_game_com_ano = df_game_com_ano.filter(pl.col("ano_temporada").is_not_null())
        
        anos_unicos = df_game_com_ano.select("ano_temporada").unique().sort("ano_temporada")

        dados = []
        temporada_id = 1

        for row in anos_unicos.iter_rows(named=True):
            ano = row["ano_temporada"]

            temporada_nome = f"{ano}-{str(ano + 1)[-2:]}"

            jogos_temporada = df_game_com_ano.filter(pl.col("ano_temporada") == ano)

            if len(jogos_temporada) > 0:
                datas = jogos_temporada.select("game_date").to_series()

                datas_parseadas = []
                for d in datas:
                    data_parsed = parsear_data(str(d))
                    if data_parsed:
                        datas_parseadas.append(data_parsed)

                if datas_parseadas:
                    data_inicio = min(datas_parseadas)
                    data_fim = max(datas_parseadas)
                else:
                    data_inicio = None
                    data_fim = None

                jogos_temporada_normalizado = jogos_temporada.with_columns(
                    pl.col("season_type").map_elements(normalizar_season_type, return_dtype=pl.Utf8).alias("season_type_normalizado")
                )
                
                jogos_playoffs = jogos_temporada_normalizado.filter(
                    pl.col("season_type_normalizado") == "Playoffs",
                )
                jogos_regulares = jogos_temporada_normalizado.filter(
                    pl.col("season_type_normalizado") == "Regular Season",
                )

                if len(jogos_playoffs) > 0:
                    datas_playoffs = jogos_playoffs.select("game_date").to_series()
                    datas_playoffs_parseadas = []
                    for d in datas_playoffs:
                        data_parsed = parsear_data(str(d))
                        if data_parsed:
                            datas_playoffs_parseadas.append(data_parsed)

                    if datas_playoffs_parseadas:
                        data_inicio_playoffs = min(datas_playoffs_parseadas)
                        data_fim_playoffs = max(datas_playoffs_parseadas)
                    else:
                        data_inicio_playoffs = None
                        data_fim_playoffs = None
                else:
                    data_inicio_playoffs = None
                    data_fim_playoffs = None

                numero_jogos_playoffs = len(jogos_playoffs)
                numero_jogos_regulares = len(jogos_regulares)
            else:
                data_inicio = None
                data_fim = None
                data_inicio_playoffs = None
                data_fim_playoffs = None
                numero_jogos_regulares = None
                numero_jogos_playoffs = None

            dados.append(
                {
                    "temporada_id": temporada_id,
                    "ano_temporada": ano,
                    "temporada_nome": temporada_nome,
                    "data_inicio": data_inicio,
                    "data_fim": data_fim,
                    "data_inicio_playoffs": data_inicio_playoffs,
                    "data_fim_playoffs": data_fim_playoffs,
                    "numero_jogos_regulares": numero_jogos_regulares,
                    "numero_jogos_playoffs": numero_jogos_playoffs,
                },
            )

            temporada_id += 1

        schema = {
            "temporada_id": pl.Int64,
            "ano_temporada": pl.Int64,
            "temporada_nome": pl.Utf8,
            "data_inicio": pl.Date,
            "data_fim": pl.Date,
            "data_inicio_playoffs": pl.Date,
            "data_fim_playoffs": pl.Date,
            "numero_jogos_regulares": pl.Int64,
            "numero_jogos_playoffs": pl.Int64,
        }
        
        df_dim = pl.DataFrame(dados, schema=schema, strict=False)

        logger.info(f"dim_temporada transformado: {len(df_dim)} registros")
        return df_dim

    except Exception as e:
        logger.error(f"Erro ao transformar dim_temporada: {e}")
        raise


def transform_dim_jogador(
    df_player: pl.DataFrame,
    df_common_player_info: pl.DataFrame | None = None,
    df_draft_history: pl.DataFrame | None = None,
) -> pl.DataFrame:
    """Transforma dados para criar a dimensão dim_jogador.

    Args:
        df_player: DataFrame com dados de player.csv
        df_common_player_info: DataFrame opcional com dados de common_player_info.csv
        df_draft_history: DataFrame opcional com dados de draft_history.csv

    Returns:
        DataFrame com a estrutura de dim_jogador

    """
    logger.info("Transformando dim_jogador...")

    try:
        df_dim = df_player.select(
            [
                pl.col("id").alias("jogador_id"),
                pl.col("full_name").alias("nome_completo"),
                pl.col("is_active").alias("is_active"),
            ],
        )

        if df_common_player_info is not None and len(df_common_player_info) > 0:
            df_info = df_common_player_info.select(
                [
                    pl.col("person_id").alias("jogador_id"),
                    pl.col("birthdate").alias("data_nascimento"),
                    pl.col("height").alias("altura"),
                    pl.col("weight").alias("peso"),
                    pl.col("position").alias("posicao"),
                    pl.col("country").alias("pais_origem"),
                    pl.col("school").alias("universidade"),
                    pl.col("draft_year").alias("ano_draft"),
                    pl.col("team_id").alias("time_atual_id"),
                ],
            )

            df_dim = df_dim.join(df_info, on="jogador_id", how="left")
        else:
            df_dim = df_dim.with_columns(
                [
                    pl.lit(None).cast(pl.Date).alias("data_nascimento"),
                    pl.lit(None).cast(pl.Float64).alias("altura"),
                    pl.lit(None).cast(pl.Float64).alias("peso"),
                    pl.lit(None).cast(pl.Utf8).alias("posicao"),
                    pl.lit(None).cast(pl.Utf8).alias("pais_origem"),
                    pl.lit(None).cast(pl.Utf8).alias("universidade"),
                    pl.lit(None).cast(pl.Int64).alias("ano_draft"),
                    pl.lit(None).cast(pl.Int64).alias("time_atual_id"),
                ],
            )

        if df_draft_history is not None and len(df_draft_history) > 0:
            df_draft = (
                df_draft_history.select(
                    [
                        pl.col("person_id").alias("jogador_id"),
                        pl.col("overall_pick").alias("pick_draft"),
                        pl.col("team_id").alias("time_draft_id"),
                    ],
                )
                .sort("pick_draft")
                .group_by("jogador_id")
                .first()
            )

            df_dim = df_dim.join(df_draft, on="jogador_id", how="left")
        else:
            df_dim = df_dim.with_columns(
                [
                    pl.lit(None).cast(pl.Int64).alias("pick_draft"),
                    pl.lit(None).cast(pl.Int64).alias("time_draft_id"),
                ],
            )

        if "time_atual_id" not in df_dim.columns:
            df_dim = df_dim.with_columns(
                [
                    pl.lit(None).cast(pl.Int64).alias("time_atual_id"),
                ],
            )

        df_dim = df_dim.with_columns(
            [
                pl.col("is_active").map_elements(
                    converter_para_bool, return_dtype=pl.Boolean,
                ),
                pl.col("data_nascimento").map_elements(
                    lambda x: parsear_data(str(x)) if x else None, return_dtype=pl.Date,
                ),
                pl.col("altura").map_elements(
                    converter_altura_pes_polegadas_para_metros, return_dtype=pl.Float64,
                ),
                pl.col("peso").map_elements(
                    converter_para_float, return_dtype=pl.Float64,
                ),
                pl.col("ano_draft").map_elements(
                    converter_para_int, return_dtype=pl.Int64,
                ),
                pl.col("pick_draft").map_elements(
                    converter_para_int, return_dtype=pl.Int64,
                ),
                pl.col("time_draft_id").map_elements(
                    converter_para_int, return_dtype=pl.Int64,
                ),
                pl.col("time_atual_id")
                .map_elements(
                    lambda x: None if (x == 0 or x == "0" or x is None) else int(x),
                    return_dtype=pl.Int64,
                ),
            ],
        )

        df_dim = df_dim.with_columns(
            [
                pl.col("nome_completo").map_elements(
                    normalizar_string, return_dtype=pl.Utf8,
                ),
                pl.col("posicao").map_elements(normalizar_string, return_dtype=pl.Utf8),
                pl.col("pais_origem").map_elements(
                    normalizar_string, return_dtype=pl.Utf8,
                ),
                pl.col("universidade").map_elements(
                    normalizar_string, return_dtype=pl.Utf8,
                ),
            ],
        )

        logger.info(f"dim_jogador transformado: {len(df_dim)} registros")
        return df_dim

    except Exception as e:
        logger.error(f"Erro ao transformar dim_jogador: {e}")
        raise


def transform_fato_jogos(
    df_game: pl.DataFrame,
    df_game_info: pl.DataFrame | None = None,
    df_game_summary: pl.DataFrame | None = None,
    df_other_stats: pl.DataFrame | None = None,
    df_dim_tempo: pl.DataFrame | None = None,
    df_dim_time: pl.DataFrame | None = None,
    df_dim_temporada: pl.DataFrame | None = None,
    df_dim_tipo_jogo: pl.DataFrame | None = None,
) -> pl.DataFrame:
    """Transforma dados para criar a tabela fato fato_jogos.

    Consolida dados de múltiplos CSVs e faz join com as dimensões para obter
    as chaves estrangeiras.

    Args:
        df_game: DataFrame com dados de game.csv
        df_game_info: DataFrame opcional com dados de game_info.csv
        df_game_summary: DataFrame opcional com dados de game_summary.csv
        df_other_stats: DataFrame opcional com dados de other_stats.csv
        df_dim_tempo: DataFrame da dimensão tempo (para lookup de data_id)
        df_dim_time: DataFrame da dimensão time (para lookup de time_id)
        df_dim_temporada: DataFrame da dimensão temporada (para lookup de temporada_id)
        df_dim_tipo_jogo: DataFrame da dimensão tipo_jogo (para lookup de tipo_jogo_id)

    Returns:
        DataFrame com a estrutura de fato_jogos

    """
    logger.info("Transformando fato_jogos...")

    try:
        df_game_limpo = df_game.unique(subset=["game_id"], keep="first")
        
        if len(df_game_limpo) < len(df_game):
            duplicados_removidos = len(df_game) - len(df_game_limpo)
            logger.info(
                f"Removidos {duplicados_removidos} registros duplicados de game.csv "
                f"({len(df_game)} -> {len(df_game_limpo)})",
            )
        
        df_fato = df_game_limpo.select(
            [
                pl.col("game_id").alias("jogo_id"),
                pl.col("game_date").alias("game_date"),
                pl.col("team_id_home").alias("team_id_home"),
                pl.col("team_id_away").alias("team_id_away"),
                pl.col("season_id").alias("season_id"),
                pl.col("season_type").alias("season_type"),
                pl.col("pts_home").alias("pts_mandante"),
                pl.col("fgm_home").alias("fg_mandante"),
                pl.col("fga_home").alias("fga_mandante"),
                pl.col("fg3m_home").alias("fg3_mandante"),
                pl.col("fg3a_home").alias("fg3a_mandante"),
                pl.col("ftm_home").alias("ft_mandante"),
                pl.col("fta_home").alias("fta_mandante"),
                pl.col("oreb_home").alias("orb_mandante"),
                pl.col("dreb_home").alias("drb_mandante"),
                pl.col("ast_home").alias("ast_mandante"),
                pl.col("stl_home").alias("stl_mandante"),
                pl.col("blk_home").alias("blk_mandante"),
                pl.col("tov_home").alias("tov_mandante"),
                pl.col("pf_home").alias("pf_mandante"),
                pl.col("plus_minus_home").alias("plus_minus_mandante"),
                pl.col("pts_away").alias("pts_visitante"),
                pl.col("fgm_away").alias("fg_visitante"),
                pl.col("fga_away").alias("fga_visitante"),
                pl.col("fg3m_away").alias("fg3_visitante"),
                pl.col("fg3a_away").alias("fg3a_visitante"),
                pl.col("ftm_away").alias("ft_visitante"),
                pl.col("fta_away").alias("fta_visitante"),
                pl.col("oreb_away").alias("orb_visitante"),
                pl.col("dreb_away").alias("drb_visitante"),
                pl.col("ast_away").alias("ast_visitante"),
                pl.col("stl_away").alias("stl_visitante"),
                pl.col("blk_away").alias("blk_visitante"),
                pl.col("tov_away").alias("tov_visitante"),
                pl.col("pf_away").alias("pf_visitante"),
                pl.col("plus_minus_away").alias("plus_minus_visitante"),
            ],
        )

        if df_game_info is not None and len(df_game_info) > 0:
            df_game_info_limpo = df_game_info.unique(subset=["game_id"], keep="first")
            if len(df_game_info_limpo) < len(df_game_info):
                logger.info(
                    f"Removidos {len(df_game_info) - len(df_game_info_limpo)} registros duplicados de game_info.csv",
                )
            
            df_info = df_game_info_limpo.select(
                [
                    pl.col("game_id").alias("jogo_id"),
                    pl.col("attendance").alias("publico"),
                ],
            )
            df_fato = df_fato.join(
                df_info.select(["jogo_id", "publico"]), on="jogo_id", how="left",
            )
        else:
            df_fato = df_fato.with_columns(
                [pl.lit(None).cast(pl.Int64).alias("publico")],
            )

        if df_other_stats is not None and len(df_other_stats) > 0:
            df_other_stats_limpo = df_other_stats.unique(subset=["game_id"], keep="first")
            if len(df_other_stats_limpo) < len(df_other_stats):
                logger.info(
                    f"Removidos {len(df_other_stats) - len(df_other_stats_limpo)} registros duplicados de other_stats.csv",
                )
            
            df_stats = df_other_stats_limpo.select(
                [
                    pl.col("game_id").alias("jogo_id"),
                    pl.col("pts_paint_home").alias("pts_paint_mandante"),
                    pl.col("pts_2nd_chance_home").alias("pts_2nd_chance_mandante"),
                    pl.col("pts_fb_home").alias("pts_fb_mandante"),
                    pl.col("pts_off_to_home").alias("pts_off_tov_mandante"),
                    pl.col("pts_paint_away").alias("pts_paint_visitante"),
                    pl.col("pts_2nd_chance_away").alias("pts_2nd_chance_visitante"),
                    pl.col("pts_fb_away").alias("pts_fb_visitante"),
                    pl.col("pts_off_to_away").alias("pts_off_tov_visitante"),
                ],
            )
            df_fato = df_fato.join(df_stats, on="jogo_id", how="left")
        else:
            df_fato = df_fato.with_columns(
                [
                    pl.lit(None).cast(pl.Int64).alias("pts_paint_mandante"),
                    pl.lit(None).cast(pl.Int64).alias("pts_2nd_chance_mandante"),
                    pl.lit(None).cast(pl.Int64).alias("pts_fb_mandante"),
                    pl.lit(None).cast(pl.Int64).alias("pts_off_tov_mandante"),
                    pl.lit(None).cast(pl.Int64).alias("pts_paint_visitante"),
                    pl.lit(None).cast(pl.Int64).alias("pts_2nd_chance_visitante"),
                    pl.lit(None).cast(pl.Int64).alias("pts_fb_visitante"),
                    pl.lit(None).cast(pl.Int64).alias("pts_off_tov_visitante"),
                ],
            )

        df_fato = df_fato.with_columns(
            [
                pl.col("game_date")
                .map_elements(
                    lambda x: parsear_data(str(x)) if x else None, return_dtype=pl.Date,
                )
                .alias("data_completa"),
            ],
        )

        df_fato = df_fato.with_columns(
            [
                pl.col("data_completa")
                .map_elements(
                    lambda x: formatar_data_id(x) if x else None, return_dtype=pl.Int64,
                )
                .alias("data_id"),
            ],
        )

        registros_antes_validacao = len(df_fato)
        if df_dim_tempo is not None:
            df_tempo_lookup = df_dim_tempo.select(
                [
                    pl.col("data_id"),
                ],
            )
            registros_data_invalida = df_fato.join(
                df_tempo_lookup,
                on="data_id",
                how="anti",
            ).height
            
            if registros_data_invalida > 0:
                logger.warning(
                    f"Encontrados {registros_data_invalida} registros com data_id inválido "
                    f"(fora do período 1946-11-01 a 2023-06-12)",
                )
            
            df_fato = df_fato.join(
                df_tempo_lookup,
                on="data_id",
                how="inner",
            )
            registros_apos_validacao = len(df_fato)
            if registros_antes_validacao != registros_apos_validacao:
                logger.info(
                    f"Validação de data_id: {registros_antes_validacao} -> {registros_apos_validacao} registros "
                    f"({registros_antes_validacao - registros_apos_validacao} removidos)",
                )
            else:
                logger.info(
                    f"Validação de data_id: todos os {registros_apos_validacao} registros têm data_id válido",
                )
        else:
            logger.warning("dim_tempo não disponível, pulando validação de data_id")

        if df_dim_temporada is not None:
            df_temp_lookup = df_dim_temporada.select(
                [
                    pl.col("temporada_id"),
                    pl.col("ano_temporada"),
                ],
            )
            df_fato = df_fato.with_columns(
                [
                    pl.col("season_id")
                    .map_elements(
                        extrair_ano_temporada, return_dtype=pl.Int64,
                    )
                    .alias("ano_temporada"),
                ],
            )

            df_fato = df_fato.join(df_temp_lookup, on="ano_temporada", how="left").drop(
                "ano_temporada",
            )
            
            registros_sem_temporada = df_fato.filter(pl.col("temporada_id").is_null()).height
            if registros_sem_temporada > 0:
                logger.warning(
                    f"Encontrados {registros_sem_temporada} registros sem temporada_id válido",
                )
        else:
            df_fato = df_fato.with_columns(
                [pl.lit(None).cast(pl.Int64).alias("temporada_id")],
            )

        if df_dim_tipo_jogo is not None:
            df_fato = df_fato.with_columns(
                [
                    pl.col("season_type")
                    .map_elements(
                        lambda x: normalizar_season_type(x) if x else None, return_dtype=pl.Utf8,
                    )
                    .alias("season_type_normalizado"),
                ],
            )
            
            df_tipo_lookup = df_dim_tipo_jogo.select(
                [
                    pl.col("tipo_jogo_id"),
                    pl.col("tipo")
                    .map_elements(
                        lambda x: normalizar_season_type(x) if x else None, return_dtype=pl.Utf8,
                    )
                    .alias("season_type_lookup"),
                ],
            )
            
            df_fato = df_fato.join(
                df_tipo_lookup,
                left_on="season_type_normalizado",
                right_on="season_type_lookup",
                how="left",
            )
            
            colunas_para_remover = []
            if "season_type_lookup" in df_fato.columns:
                colunas_para_remover.append("season_type_lookup")
            if "season_type_normalizado" in df_fato.columns:
                colunas_para_remover.append("season_type_normalizado")
            
            if colunas_para_remover:
                df_fato = df_fato.drop(colunas_para_remover)
            
            registros_sem_tipo = df_fato.filter(pl.col("tipo_jogo_id").is_null()).height
            if registros_sem_tipo > 0:
                logger.warning(
                    f"Encontrados {registros_sem_tipo} registros sem tipo_jogo_id válido",
                )
        else:
            df_fato = df_fato.with_columns(
                [pl.lit(None).cast(pl.Int64).alias("tipo_jogo_id")],
            )

        if df_dim_time is not None:
            df_time_home = df_dim_time.select(
                [
                    pl.col("time_id").alias("time_mandante_id"),
                    pl.col("time_id").alias("team_id_home_lookup"),
                ],
            )
            df_fato = df_fato.join(
                df_time_home,
                left_on="team_id_home",
                right_on="team_id_home_lookup",
                how="left",
            )
            
            if "team_id_home_lookup" in df_fato.columns:
                df_fato = df_fato.drop("team_id_home_lookup")

            df_time_away = df_dim_time.select(
                [
                    pl.col("time_id").alias("time_visitante_id"),
                    pl.col("time_id").alias("team_id_away_lookup"),
                ],
            )
            df_fato = df_fato.join(
                df_time_away,
                left_on="team_id_away",
                right_on="team_id_away_lookup",
                how="left",
            )
            
            if "team_id_away_lookup" in df_fato.columns:
                df_fato = df_fato.drop("team_id_away_lookup")
        else:
            df_fato = df_fato.with_columns(
                [
                    pl.lit(None).cast(pl.Int64).alias("time_mandante_id"),
                    pl.lit(None).cast(pl.Int64).alias("time_visitante_id"),
                ],
            )

        colunas_finais = [
            "jogo_id",
            "data_id",
            "data_completa",
            "time_mandante_id",
            "time_visitante_id",
            "temporada_id",
            "tipo_jogo_id",
            "publico",
            "pts_mandante",
            "fg_mandante",
            "fga_mandante",
            "fg3_mandante",
            "fg3a_mandante",
            "ft_mandante",
            "fta_mandante",
            "orb_mandante",
            "drb_mandante",
            "ast_mandante",
            "stl_mandante",
            "blk_mandante",
            "tov_mandante",
            "pf_mandante",
            "plus_minus_mandante",
            "pts_visitante",
            "fg_visitante",
            "fga_visitante",
            "fg3_visitante",
            "fg3a_visitante",
            "ft_visitante",
            "fta_visitante",
            "orb_visitante",
            "drb_visitante",
            "ast_visitante",
            "stl_visitante",
            "blk_visitante",
            "tov_visitante",
            "pf_visitante",
            "plus_minus_visitante",
            "pts_paint_mandante",
            "pts_2nd_chance_mandante",
            "pts_fb_mandante",
            "pts_off_tov_mandante",
            "pts_paint_visitante",
            "pts_2nd_chance_visitante",
            "pts_fb_visitante",
            "pts_off_tov_visitante",
        ]

        colunas_existentes = df_fato.columns
        colunas_finais_validas = [c for c in colunas_finais if c in colunas_existentes]

        df_fato = df_fato.select(colunas_finais_validas)

        colunas_int = [
            "jogo_id",
            "data_id",
            "time_mandante_id",
            "time_visitante_id",
            "temporada_id",
            "tipo_jogo_id",
            "publico",
            "pts_mandante",
            "fg_mandante",
            "fga_mandante",
            "fg3_mandante",
            "fg3a_mandante",
            "ft_mandante",
            "fta_mandante",
            "orb_mandante",
            "drb_mandante",
            "ast_mandante",
            "stl_mandante",
            "blk_mandante",
            "tov_mandante",
            "pf_mandante",
            "plus_minus_mandante",
            "pts_visitante",
            "fg_visitante",
            "fga_visitante",
            "fg3_visitante",
            "fg3a_visitante",
            "ft_visitante",
            "fta_visitante",
            "orb_visitante",
            "drb_visitante",
            "ast_visitante",
            "stl_visitante",
            "blk_visitante",
            "tov_visitante",
            "pf_visitante",
            "plus_minus_visitante",
            "pts_paint_mandante",
            "pts_2nd_chance_mandante",
            "pts_fb_mandante",
            "pts_off_tov_mandante",
            "pts_paint_visitante",
            "pts_2nd_chance_visitante",
            "pts_fb_visitante",
            "pts_off_tov_visitante",
        ]

        for col in colunas_int:
            if col in df_fato.columns:
                df_fato = df_fato.with_columns(
                    [
                        pl.col(col)
                        .map_elements(converter_para_int, return_dtype=pl.Int64)
                        .cast(pl.Int64, strict=False),
                    ],
                )

        registros_iniciais = len(df_fato)
        
        campos_obrigatorios = [
            "jogo_id",
            "data_id",
            "data_completa",
            "time_mandante_id",
            "time_visitante_id",
            "temporada_id",
            "tipo_jogo_id",
        ]
        
        for campo in campos_obrigatorios:
            if campo in df_fato.columns:
                registros_sem_campo = df_fato.filter(pl.col(campo).is_null()).height
                if registros_sem_campo > 0:
                    logger.warning(
                        f"Encontrados {registros_sem_campo} registros sem {campo} válido",
                    )
        
        if "time_mandante_id" in df_fato.columns and "time_visitante_id" in df_fato.columns:
            registros_iguais = df_fato.filter(
                pl.col("time_mandante_id") == pl.col("time_visitante_id"),
            ).height
            if registros_iguais > 0:
                logger.warning(
                    f"Encontrados {registros_iguais} registros com time_mandante_id == time_visitante_id",
                )
        
        if "pts_mandante" in df_fato.columns and "pts_visitante" in df_fato.columns:
            registros_pontos_invalidos = df_fato.filter(
                (pl.col("pts_mandante") < 0) | (pl.col("pts_visitante") < 0),
            ).height
            if registros_pontos_invalidos > 0:
                logger.warning(
                    f"Encontrados {registros_pontos_invalidos} registros com pontos negativos",
                )
        
        registros_finais = len(df_fato)
        
        if registros_finais < registros_iniciais:
            logger.warning(
                f"Registros filtrados: {registros_iniciais} -> {registros_finais}",
            )

        logger.info(f"fato_jogos transformado: {len(df_fato)} registros")
        return df_fato

    except Exception as e:
        logger.error(f"Erro ao transformar fato_jogos: {e}")
        raise
