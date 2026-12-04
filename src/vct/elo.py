"""Força dos times pelo sistema Elo, calculada só com jogos anteriores.

Cada time começa com 1500 pontos. Depois de cada jogo de mapa, o vencedor ganha e o perdedor
perde `k_factor * (resultado - esperado)` pontos, em que `esperado = 1 / (1 + 10^((Rb - Ra)/400))`.

Para cada jogo guardamos o Elo **antes** dele. Assim a variável usa apenas informação do
passado, a mesma que estaria disponível antes do início do mapa.
"""

import pandas as pd

INITIAL_RATING = 1500.0
K_FACTOR = 32.0


def expected_score(rating_a: float, rating_b: float) -> float:
    """Probabilidade de vitória do time A segundo o Elo."""
    return 1.0 / (1.0 + 10 ** ((rating_b - rating_a) / 400))


def pre_game_elo(games: pd.DataFrame, k_factor: float = K_FACTOR) -> pd.DataFrame:
    """Elo de A e de B antes de cada jogo.

    `games` precisa estar em ordem cronológica e ter as colunas `team_a`, `team_b` e
    `team_a_win`. Retorna um DataFrame com o mesmo índice e as colunas `elo_a`, `elo_b` e
    `elo_diff`.
    """
    ratings: dict[str, float] = {}
    rows = []
    for idx, row in games.iterrows():
        rating_a = ratings.get(row["team_a"], INITIAL_RATING)
        rating_b = ratings.get(row["team_b"], INITIAL_RATING)
        rows.append((idx, rating_a, rating_b))
        expected_a = expected_score(rating_a, rating_b)
        ratings[row["team_a"]] = rating_a + k_factor * (row["team_a_win"] - expected_a)
        ratings[row["team_b"]] = rating_b + k_factor * ((1 - row["team_a_win"]) - (1 - expected_a))
    out = pd.DataFrame(rows, columns=["idx", "elo_a", "elo_b"]).set_index("idx")
    out["elo_diff"] = out["elo_a"] - out["elo_b"]
    return out


def final_ratings(games: pd.DataFrame, k_factor: float = K_FACTOR) -> pd.Series:
    """Elo de cada time depois do último jogo (só para descrição)."""
    ratings: dict[str, float] = {}
    for _, row in games.iterrows():
        rating_a = ratings.get(row["team_a"], INITIAL_RATING)
        rating_b = ratings.get(row["team_b"], INITIAL_RATING)
        expected_a = expected_score(rating_a, rating_b)
        ratings[row["team_a"]] = rating_a + k_factor * (row["team_a_win"] - expected_a)
        ratings[row["team_b"]] = rating_b + k_factor * ((1 - row["team_a_win"]) - (1 - expected_a))
    return pd.Series(ratings, name="elo").sort_values(ascending=False)
