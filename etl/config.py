"""Configurações do processo ETL.

Este módulo contém todas as configurações necessárias para o processo ETL,
incluindo configurações do BigQuery, caminhos dos arquivos CSV e mapeamentos.
"""

from pathlib import Path

# ============================================================================
# CONFIGURAÇÕES DO BIGQUERY
# ============================================================================

PROJECT_ID = "projeto-nba-480516"
DATASET_ID = "nba_dw"
LOCATION = "US"

# ============================================================================
# CAMINHOS DOS ARQUIVOS CSV
# ============================================================================

# Diretório base do projeto
BASE_DIR = Path(__file__).parent.parent

# Diretório dos CSVs
CSV_DIR = BASE_DIR / "database" / "csv"

# Caminhos dos arquivos CSV
CSV_PATHS = {
    "game": CSV_DIR / "game.csv",
    "game_info": CSV_DIR / "game_info.csv",
    "game_summary": CSV_DIR / "game_summary.csv",
    "other_stats": CSV_DIR / "other_stats.csv",
    "team": CSV_DIR / "team.csv",
    "team_info_common": CSV_DIR / "team_info_common.csv",
    "player": CSV_DIR / "player.csv",
    "common_player_info": CSV_DIR / "common_player_info.csv",
    "draft_history": CSV_DIR / "draft_history.csv",
}

# ============================================================================
# CONFIGURAÇÕES DE PERÍODO
# ============================================================================

# Período de dados do DW
DATA_INICIO = "1946-11-01"
DATA_FIM = "2023-06-12"

# ============================================================================
# CONFIGURAÇÕES DE LOGGING
# ============================================================================

LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# ============================================================================
# MAPEAMENTOS DE CAMPOS
# ============================================================================

# Mapeamento de tipos de jogo
TIPO_JOGO_MAP = {
    "Regular Season": {
        "tipo": "Regular Season",
        "ordem": 1,
    },
    "Playoffs": {
        "tipo": "Playoffs",
        "ordem": 2,
    },
    "All-Star": {
        "tipo": "All-Star",
        "ordem": 3,
    },
    "Pre-Season": {
        "tipo": "Pre-Season",
        "ordem": 4,
    },
}

# Mapeamento de nomes de meses
MESES = {
    1: "Janeiro",
    2: "Fevereiro",
    3: "Março",
    4: "Abril",
    5: "Maio",
    6: "Junho",
    7: "Julho",
    8: "Agosto",
    9: "Setembro",
    10: "Outubro",
    11: "Novembro",
    12: "Dezembro",
}

# Mapeamento de dias da semana
DIAS_SEMANA = {
    1: "Segunda-feira",
    2: "Terça-feira",
    3: "Quarta-feira",
    4: "Quinta-feira",
    5: "Sexta-feira",
    6: "Sábado",
    7: "Domingo",
}
