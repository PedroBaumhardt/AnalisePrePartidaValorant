"""Leitura das tabelas e padronização de nomes de colunas."""

import pandas as pd

from vct import config

# Chave natural de um jogo de mapa, presente em quase todas as tabelas da base
GAME_KEY = ["tournament", "stage", "match_type", "match_name", "map"]


def snake_case_columns(table: pd.DataFrame) -> pd.DataFrame:
    """'Team A Attacker Score' -> 'team_a_attacker_score'."""
    table = table.copy()
    table.columns = (
        table.columns.str.strip()
        .str.lower()
        .str.replace(r"[^0-9a-z]+", "_", regex=True)
        .str.strip("_")
    )
    return table


def read_active(relative_path: str) -> pd.DataFrame:
    """Lê uma tabela de data/active/vct_2026 já com colunas em snake_case."""
    return snake_case_columns(pd.read_csv(config.ACTIVE_DIR / relative_path, low_memory=False))


def duration_to_seconds(value) -> float:
    """Converte 'mm:ss' ou 'h:mm:ss' em segundos (NaN continua NaN)."""
    if pd.isna(value):
        return float("nan")
    seconds = 0
    for part in str(value).split(":"):
        seconds = seconds * 60 + int(part)
    return float(seconds)
