"""Lado (Ataque/Defesa) de cada time no 1º tempo, a partir do desfecho dos rounds.

A forma como um round termina revela o lado de quem venceu e de quem perdeu:

| Método (vencedor)      | Lado do vencedor | Método (perdedor)              | Lado do perdedor |
|------------------------|------------------|--------------------------------|------------------|
| Detonated              | Ataque           | Failed Defused                 | Defesa           |
| Defused                | Defesa           | Detonated Denied               | Ataque           |
| Time Expiry (No Plant) | Defesa           | Time Expiry (Failed to Plant)  | Ataque           |
| Elimination            | (não revela)     | Eliminated                     | (não revela)     |

No formato MR24 o 1º tempo vai do round 1 ao 12 e os lados se invertem no round 13. Por isso a
evidência do 2º tempo (rounds 13 a 24) também serve, invertida.
"""

import numpy as np
import pandas as pd

METHOD_TO_SIDE = {
    "Detonated": "Ataque",
    "Failed Defused": "Defesa",
    "Defused": "Defesa",
    "Detonated Denied": "Ataque",
    "Time Expiry (No Plant)": "Defesa",
    "Time Expiry (Failed to Plant)": "Ataque",
}
FLIP = {"Ataque": "Defesa", "Defesa": "Ataque"}
HALF_LENGTH = 12


def first_half_side(rounds: pd.DataFrame, game_key: list[str]) -> pd.DataFrame:
    """Uma linha por (jogo, time) com o lado no 1º tempo.

    `rounds` deve ter as colunas de `game_key` mais `round_number`, `team` e `method`
    (tabela win_loss_methods_round_number em snake_case).

    Colunas retornadas:
      - side_h1: "Ataque", "Defesa" ou "Indeterminado";
      - evidence_rounds: quantos rounds do tempo regulamentar revelaram o lado.
    """
    round_sides = rounds[rounds["round_number"] <= 2 * HALF_LENGTH].copy()
    round_sides["side_in_round"] = round_sides["method"].map(METHOD_TO_SIDE)
    round_sides = round_sides.dropna(subset=["side_in_round"])
    # Converte tudo para "lado no 1º tempo": no 2º tempo, inverte
    second_half = round_sides["round_number"] > HALF_LENGTH
    round_sides["side_h1"] = np.where(second_half, round_sides["side_in_round"].map(FLIP), round_sides["side_in_round"])

    agg = (
        round_sides.groupby(game_key + ["team"])["side_h1"]
        .agg(n_sides="nunique", side_h1="first", evidence_rounds="size")
        .reset_index()
    )
    # Evidência contraditória (não deveria acontecer) vira "Indeterminado"
    agg.loc[agg["n_sides"] > 1, "side_h1"] = "Indeterminado"
    return agg.drop(columns="n_sides")


def side_in_round(side_h1: str, round_number: int) -> str | None:
    """Lado de um time num round do tempo regulamentar, dado o lado do 1º tempo."""
    if side_h1 not in FLIP or round_number > 2 * HALF_LENGTH:
        return None
    return side_h1 if round_number <= HALF_LENGTH else FLIP[side_h1]
