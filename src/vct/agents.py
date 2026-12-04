"""Função (classe) de cada agente de Valorant.

Fonte: site oficial do jogo (https://playvalorant.com/pt-br/agents/), consultado em
dezembro de 2026. Miks (lançado em 18/03/2026, patch 12.05) é Controlador.
"""

AGENT_ROLES = {
    # Duelistas
    "Jett": "Duelista", "Phoenix": "Duelista", "Raze": "Duelista", "Reyna": "Duelista",
    "Yoru": "Duelista", "Neon": "Duelista", "Iso": "Duelista", "Waylay": "Duelista",
    # Iniciadores
    "Sova": "Iniciador", "Breach": "Iniciador", "Skye": "Iniciador", "Kayo": "Iniciador",
    "Fade": "Iniciador", "Gekko": "Iniciador", "Tejo": "Iniciador",
    # Controladores
    "Brimstone": "Controlador", "Omen": "Controlador", "Viper": "Controlador",
    "Astra": "Controlador", "Harbor": "Controlador", "Clove": "Controlador", "Miks": "Controlador",
    # Sentinelas
    "Sage": "Sentinela", "Cypher": "Sentinela", "Killjoy": "Sentinela", "Chamber": "Sentinela",
    "Deadlock": "Sentinela", "Vyse": "Sentinela", "Veto": "Sentinela",
}

ROLES = ["Duelista", "Iniciador", "Controlador", "Sentinela"]
