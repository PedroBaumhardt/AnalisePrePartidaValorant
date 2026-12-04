"""Caminhos e constantes usados por todos os notebooks.

Centralizar aqui evita caminhos fixos espalhados e garante que todos os
notebooks usem a mesma semente aleatória.
"""

from pathlib import Path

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
# Dentro de cada etapa, o Game ID do vlr.gg cresce com o tempo e serve de desempate.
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
