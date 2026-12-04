"""Estilo dos gráficos estáticos (matplotlib/seaborn) e funções auxiliares.

Paleta: referência validada para daltonismo (ordem fixa dos slots, nunca ciclada).
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportion_confint

from vct import config

# Slots categóricos em ordem fixa
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = (
    "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647",
)
CATEGORICAL = [BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED]
SEQUENTIAL_CMAP = "Blues"
NEUTRAL = "#9c9c9c"
TEXT = "#191919"
TEXT_SECONDARY = "#666666"
GRID = "#e6e6e6"

# Cores fixas por entidade (a cor segue a entidade, não a posição)
SIDE_COLORS = {"Ataque": ORANGE, "Defesa": BLUE}
ROLE_COLORS = {"Duelista": RED, "Iniciador": AQUA, "Controlador": VIOLET, "Sentinela": YELLOW}


def setup() -> None:
    """Aplica o estilo padrão: eixos e grade discretos, linhas finas, fonte legível."""
    plt.rcParams.update({
        "figure.figsize": (9, 5),
        "figure.dpi": 110,
        "savefig.dpi": 150,
        "savefig.bbox": "tight",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": NEUTRAL,
        "axes.labelcolor": TEXT,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.labelsize": 11,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": TEXT_SECONDARY,
        "ytick.color": TEXT_SECONDARY,
        "lines.linewidth": 2,
        "legend.frameon": False,
        "axes.prop_cycle": plt.cycler(color=CATEGORICAL),
    })


def save(fig, name: str) -> None:
    """Salva a figura em reports/figures/<name>.png."""
    config.FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIGURES_DIR / f"{name}.png")


def win_rate_ci(wins: pd.Series, total: pd.Series, alpha: float = 0.05) -> pd.DataFrame:
    """Taxa de vitória com intervalo de confiança de Wilson (em %)."""
    low, high = proportion_confint(wins, total, alpha=alpha, method="wilson")
    rate = wins / total
    return pd.DataFrame({
        "vitorias": wins, "jogos": total,
        "taxa_%": 100 * rate, "ic_inf_%": 100 * np.asarray(low), "ic_sup_%": 100 * np.asarray(high),
    })
