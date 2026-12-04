"""Variáveis do modelo e transformadores sem vazamento de informação."""

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

from vct.agents import AGENT_ROLES, ROLES

CATEGORICAL = ["map", "a_picked_map", "a_side_h1"]
AGENT_FEATURES = [f"agent_{agent}" for agent in sorted(AGENT_ROLES)]
ROLE_FEATURES = [f"role_{role.lower()}_diff" for role in ROLES]
STRENGTH_FEATURES = ["elo_diff"]
TARGET = "team_a_win"


class RareAgentFilter(BaseEstimator, TransformerMixin):
    """Descarta colunas de agentes que aparecem em poucos jogos.

    A frequência é calculada no `fit`, ou seja, **só com os dados de treino**. Assim o corte
    não usa nenhuma informação do conjunto de teste.
    """

    def __init__(self, min_games: int = 30):
        self.min_games = min_games

    def fit(self, features, target=None):
        features = pd.DataFrame(features)
        counts = (features != 0).sum()
        self.keep_ = counts[counts >= self.min_games].index.tolist()
        self.dropped_ = counts[counts < self.min_games].index.tolist()
        return self

    def transform(self, features):
        return pd.DataFrame(features)[self.keep_]

    def get_feature_names_out(self, input_features=None):
        return np.asarray(self.keep_, dtype=object)
