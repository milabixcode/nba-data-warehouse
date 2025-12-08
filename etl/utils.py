"""Funções utilitárias para o processo ETL.

Este módulo contém funções auxiliares para validação, logging,
formatação de datas e conversão de tipos.
"""

import logging
from datetime import date, datetime
from typing import Any

from etl.config import LOG_FORMAT, LOG_LEVEL


def setup_logger(name: str = "etl") -> logging.Logger:
    """Configura e retorna um logger.

    Args:
        name: Nome do logger

    Returns:
        Logger configurado

    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, LOG_LEVEL))

    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setLevel(getattr(logging, LOG_LEVEL))
        formatter = logging.Formatter(LOG_FORMAT)
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger


def validar_data(data_str: str, formato: str = "%Y-%m-%d") -> bool:
    """Valida se uma string representa uma data válida.

    Args:
        data_str: String com a data
        formato: Formato esperado da data

    Returns:
        True se a data é válida, False caso contrário

    """
    try:
        datetime.strptime(data_str, formato)
        return True
    except (ValueError, TypeError):
        return False


def validar_data_periodo(data: date, data_inicio: str, data_fim: str) -> bool:
    """Valida se uma data está dentro do período válido.

    Args:
        data: Data a validar
        data_inicio: Data de início do período (formato YYYY-MM-DD)
        data_fim: Data de fim do período (formato YYYY-MM-DD)

    Returns:
        True se a data está no período válido

    """
    inicio = datetime.strptime(data_inicio, "%Y-%m-%d").date()
    fim = datetime.strptime(data_fim, "%Y-%m-%d").date()
    return inicio <= data <= fim


def validar_pontos(pontos: int | None) -> bool:
    """Valida se o valor de pontos é válido (>= 0).

    Args:
        pontos: Valor de pontos a validar

    Returns:
        True se válido, False caso contrário

    """
    if pontos is None:
        return True
    return pontos >= 0


def formatar_data_id(data: date) -> int:
    """Converte uma data para o formato data_id (YYYYMMDD).

    Args:
        data: Data a converter

    Returns:
        data_id no formato YYYYMMDD

    """
    return int(data.strftime("%Y%m%d"))


def parsear_data(data_str: str, formato: str = "%Y-%m-%d") -> date | None:
    """Converte uma string em um objeto date.

    Args:
        data_str: String com a data
        formato: Formato esperado da data

    Returns:
        Objeto date ou None se inválido

    """
    try:
        if isinstance(data_str, str):
            data_str = data_str.split()[0]
        return datetime.strptime(data_str, formato).date()
    except (ValueError, TypeError, AttributeError):
        return None


def normalizar_string(valor: str | None) -> str | None:
    """Normaliza uma string (trim e strip).

    Args:
        valor: String a normalizar

    Returns:
        String normalizada ou None

    """
    if valor is None:
        return None
    if isinstance(valor, str):
        return valor.strip()
    return str(valor).strip()


def normalizar_season_type(season_type: str | None) -> str | None:
    """Normaliza um season_type para comparação (trim, strip e case handling).

    Normaliza variações como "All Star" e "All-Star" para o mesmo valor.

    Args:
        season_type: String com o tipo de temporada

    Returns:
        String normalizada ou None

    """
    if season_type is None:
        return None
    if isinstance(season_type, str):
        normalized = season_type.strip()
        if normalized.lower() in ("all star", "all-star"):
            return "All-Star"
        if normalized.lower() in ("pre season", "pre-season"):
            return "Pre-Season"
        return normalized
    return str(season_type).strip()


def converter_para_int(valor: Any) -> int | None:
    """Converte um valor para inteiro.

    Args:
        valor: Valor a converter

    Returns:
        Inteiro ou None se não for possível converter

    """
    if valor is None:
        return None
    try:
        return int(float(valor))
    except (ValueError, TypeError):
        return None


def converter_para_float(valor: Any) -> float | None:
    """Converte um valor para float.

    Args:
        valor: Valor a converter

    Returns:
        Float ou None se não for possível converter

    """
    if valor is None:
        return None
    try:
        return float(valor)
    except (ValueError, TypeError):
        return None


def converter_altura_pes_polegadas_para_metros(altura_str: str | None) -> float | None:
    """Converte altura de formato pés-polegadas para metros.

    Converte formato "6-10" (6 pés, 10 polegadas) para metros.
    Fórmula: (pés * 0.3048) + (polegadas * 0.0254)

    Args:
        altura_str: String no formato "pés-polegadas" (ex: "6-10", "7-2")

    Returns:
        Altura em metros (float) ou None se não for possível converter

    """
    if altura_str is None:
        return None

    altura_str = altura_str.strip()

    if not altura_str or altura_str == "":
        return None

    try:
        partes = altura_str.split("-")
        if len(partes) != 2:
            return None

        pes = int(partes[0])
        polegadas = int(partes[1])

        metros = (pes * 0.3048) + (polegadas * 0.0254)

        return round(metros, 2)
    except (ValueError, TypeError, IndexError):
        return None


def converter_para_bool(valor: Any) -> bool | None:
    """Converte um valor para booleano.

    Args:
        valor: Valor a converter

    Returns:
        Booleano ou None se não for possível converter

    """
    if valor is None:
        return None
    if isinstance(valor, bool):
        return valor
    if isinstance(valor, (int, float)):
        return bool(valor)
    if isinstance(valor, str):
        return valor.lower() in ("true", "1", "yes", "t")
    return None


def obter_temporada_nba(data: date) -> str:
    """Obtém a temporada da NBA para uma data.

    A temporada da NBA geralmente vai de outubro a junho do ano seguinte.
    Exemplo: 2022-10-15 -> "2022-23"

    Args:
        data: Data a analisar

    Returns:
        String com a temporada no formato "YYYY-YY"

    """
    ano = data.year
    mes = data.month

    if mes >= 10:
        return f"{ano}-{str(ano + 1)[-2:]}"
    return f"{ano - 1}-{str(ano)[-2:]}"


def obter_mes_temporada(data: date) -> int:
    """Obtém o mês dentro da temporada NBA (1-12).

    A temporada começa em outubro (mês 1) e vai até setembro (mês 12).

    Args:
        data: Data a analisar

    Returns:
        Mês da temporada (1-12)

    """
    mes = data.month
    if mes >= 10:
        return mes - 9
    return mes + 3


def extrair_ano_temporada(season_id: Any) -> int | None:
    """Extrai o ano da temporada de um season_id de forma consistente.

    O season_id pode ter diferentes formatos:
    - 12005 -> 2005
    - 12022 -> 2022
    - 21946 -> 1946
    - 22022 -> 2022
    - 1946 -> 1946
    - 2022 -> 2022

    Args:
        season_id: ID da temporada (pode ser int, str, etc.)

    Returns:
        Ano da temporada ou None se não for possível extrair

    """
    if season_id is None:
        return None

    try:
        ano_str = str(season_id)
        if len(ano_str) == 5:
            return int(ano_str[1:5])
        elif len(ano_str) >= 4:
            return int(ano_str[:4])
        return int(ano_str)
    except (ValueError, TypeError):
        return None
