"""Caminhos e constantes usados por todos os notebooks.

Centralizar aqui evita caminhos fixos espalhados e garante que todos os
notebooks usem a mesma semente aleatória.
"""

from pathlib import Path

import pandas as pd

# Raiz do projeto: src/vct/config.py -> sobe três níveis
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Base do Kaggle
KAGGLE_DATASET = "ryanluong1/valorant-champion-tour-2021-2023-data"
KAGGLE_URL = f"https://www.kaggle.com/datasets/{KAGGLE_DATASET}"
SEASON = "vct_2026"

# Pastas de dados
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"                       # base completa, como baixada
RAW_SEASON_DIR = RAW_DIR / SEASON                # só a temporada 2026
ACTIVE_DIR = DATA_DIR / "active" / SEASON        # tabelas usadas, como vieram da base
INTERIM_DIR = DATA_DIR / "interim"               # tabelas limpas (saída do notebook 2)
PROCESSED_DIR = DATA_DIR / "processed"           # tabela analítica (1 linha por jogo de mapa)

# Saídas
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
RESULTS_DIR = REPORTS_DIR / "results"

# Reprodutibilidade
RANDOM_STATE = 42

# Nível de significância dos testes de hipóteses
ALPHA = 0.05


def ensure_dirs() -> None:
    """Cria as pastas de saída, caso ainda não existam."""
    for path in (RAW_DIR, ACTIVE_DIR, INTERIM_DIR, PROCESSED_DIR, FIGURES_DIR, RESULTS_DIR):
        path.mkdir(parents=True, exist_ok=True)


# Ordem cronológica das etapas da temporada 2026 (a base não traz datas).
TOURNAMENT_PHASE_ORDER = {
    "Kickoff": 1,
    "Masters Santiago": 2,
    "Stage 1": 3,
    "Masters London": 4,
    "Stage 2": 5,
    "Champions": 6,
}


def tournament_phase(tournament: str) -> int:
    """Número da etapa (1 a 6) a partir do nome do torneio."""
    for key, order in TOURNAMENT_PHASE_ORDER.items():
        if key in tournament:
            return order
    raise ValueError(f"Torneio sem etapa conhecida: {tournament}")


# Ordem das fases dentro de um torneio
STAGE_ORDER = {"Main Event": 1, "Swiss Stage": 1, "Group Stage": 1, "Play-Ins": 2, "Playoffs": 3}

# Ordem das rodadas dentro de uma fase. O game_id do vlr.gg NÃO serve para isso: o site cria as
# páginas de uma chave inteira de uma vez, na ordem da chave (chave de cima, depois a de baixo).
# Assim a Grand Final recebe um ID menor que as rodadas da chave de baixo, e os playoffs do
# Masters London receberam IDs menores que o Swiss Stage.
# Cada rodada recebe um número maior que o de todas as rodadas que a alimentam (de onde vêm os
# times). Assim os jogos de um mesmo time ficam sempre na ordem em que aconteceram.
FIXED_ROUND_ORDER = {
    "Upper Quarterfinals": 2, "Upper Semifinals": 3, "Upper Final": 4,
    "Middle Final": 6, "Lower Final": 9, "Grand Final": 10,
    "Seeding": 20,  # partidas de desempate, depois de todas as semanas da fase de grupos
}


def match_round(match_type: str) -> int:
    """Posição da rodada (`match_type`) dentro da fase. Rodadas paralelas têm o mesmo número."""
    if match_type in FIXED_ROUND_ORDER:
        return FIXED_ROUND_ORDER[match_type]
    words = match_type.split()
    if words[0] == "Week":                            # fase de grupos regional: Week 1, Week 2...
        return int(words[1])
    if words[0] == "Round":                           # Swiss Stage: Round 1, Round 2 (1-0)...
        return int(words[1])
    if words[1] == "Round":                           # Upper/Middle/Lower Round n
        number = int(words[2])
        return number + {"Upper": 0, "Middle": 1, "Lower": 2}[words[0]]
    if words[0] == "Opening":                         # grupos do Champions (formato GSL)
        return 1
    if words[0] in ("Winner's", "Elimination"):
        return 2
    if words[0] == "Decider":
        return 3
    raise ValueError(f"Rodada sem ordem conhecida: {match_type}")


def time_order(games: pd.DataFrame) -> pd.Series:
    """Posição cronológica de cada linha (0, 1, 2...), pela chave (etapa, fase, rodada, game_id).

    O `game_id` só desempata jogos da mesma rodada, como os mapas de uma série, que são criados
    em sequência.
    """
    key = pd.DataFrame({
        "phase": games["tournament"].map(tournament_phase),
        "stage": games["stage"].map(STAGE_ORDER),
        "round": games["match_type"].map(match_round),
        "game_id": games["game_id"],
    })
    if key["stage"].isna().any():
        raise ValueError(f"Fase sem ordem conhecida: {sorted(games.loc[key['stage'].isna(), 'stage'].unique())}")
    order = key.sort_values(["phase", "stage", "round", "game_id"]).index
    return pd.Series(range(len(games)), index=order).reindex(games.index)
