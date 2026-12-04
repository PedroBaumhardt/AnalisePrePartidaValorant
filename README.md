# Análise pré-partida no VCT 2026

Trabalho prático de Fundamentos da Ciência dos Dados. O projeto investiga como fatores
conhecidos **antes** de um jogo de Valorant profissional se relacionam com o vencedor do mapa:

- o mapa;
- a composição de agentes de cada time;
- quem escolheu o mapa no draft;
- o lado inicial (Ataque ou Defesa).

## Base de dados

- **Valorant Champion Tour 2021–2026 Data** (Kaggle):
  <https://www.kaggle.com/datasets/ryanluong1/valorant-champion-tour-2021-2023-data>.
  O identificador ainda diz "2021-2023", mas o conteúdo vai até 2026.
- Origem: raspagem do [vlr.gg](https://www.vlr.gg) com partidas oficiais do VCT.
- Recorte: **somente a temporada 2026**.
- A data do download e a última atualização da base ficam registradas em
  `data/raw/download_info.json`, gerado pelo notebook 1.

## Como executar

### 1. Pré-requisitos
- [uv](https://docs.astral.sh/uv/) instalado.
- Credencial da API do Kaggle. No site, vá em *Settings → API → Create New Token* e salve o
  `kaggle.json` em `~/.kaggle/kaggle.json` (no Windows, `C:\Users\<usuario>\.kaggle\kaggle.json`).
  Alternativa: definir as variáveis `KAGGLE_USERNAME` e `KAGGLE_KEY`.

### 2. Ambiente
```bash
uv sync
```
Isso instala Python ≥ 3.12, as dependências e o pacote local `vct` (pasta `src/vct`).
O pacote guarda os caminhos e a semente aleatória usados por todos os notebooks.

### 3. Notebooks (executar na ordem)
```bash
uv run jupyter lab
```

| Notebook | Conteúdo |
|---|---|
| `notebooks/1-Baixando-a-base.ipynb` | Download, recorte 2026, inventário e seleção das tabelas |
| `notebooks/2-PreProcessamento-inicial.ipynb` | Qualidade dos dados e limpeza por tabela |
| `notebooks/3-Tabela-analitica.ipynb` | Tabela com uma linha por jogo de mapa |
| `notebooks/4-Analise-exploratoria.ipynb` | Análise descritiva e exploratória |
| `notebooks/5-Outliers.ipynb` | Detecção e tratamento de outliers |
| `notebooks/6-Testes-de-hipoteses.ipynb` | Testes de hipóteses |
| `notebooks/7-Modelagem.ipynb` | Modelo supervisionado |
| `notebooks/8-Apresentacao.ipynb` | Apresentação (slides) |

Para executar tudo pela linha de comando:
```bash
uv run jupyter nbconvert --execute --to notebook --inplace notebooks/*.ipynb
```

### 4. Apresentação
- Ao vivo: abrir `8-Apresentacao.ipynb` no JupyterLab e usar o RISE (botão de slides).
- Arquivo HTML:
  ```bash
  uv run jupyter nbconvert --to slides --no-input notebooks/8-Apresentacao.ipynb --output-dir reports/ --output apresentacao
  ```

### 5. Relatório técnico
O relatório é o `reports/relatorio.md`, com as figuras de `reports/figures/`.

## Estrutura

```
data/raw/            base baixada (não versionada)
data/active/         tabelas de 2026 usadas no projeto (não versionada)
data/interim/        tabelas limpas, saída do notebook 2 (não versionada)
data/processed/      tabelas analíticas games.csv e team_games.csv (não versionada)
notebooks/           análises, na ordem de execução
src/vct/             configuração e funções compartilhadas (ver abaixo)
reports/figures/     gráficos gerados (Figuras 1–17, versionados porque o relatório os usa)
reports/results/     tabelas e métricas geradas, JSON/CSV (não versionada)
reports/relatorio.md relatório técnico
reports/apresentacao.slides.html  slides exportados (não versionado)
```

### Pacote `src/vct`

| Módulo | Conteúdo |
|---|---|
| `config.py` | caminhos, semente (`RANDOM_STATE = 42`), α = 0,05 e ordem das etapas da temporada |
| `data.py` | leitura das tabelas, colunas em `snake_case`, chave de jogo e conversão de duração |
| `agents.py` | função (Duelista/Iniciador/Controlador/Sentinela) de cada um dos 29 agentes |
| `sides.py` | lado inicial de cada time a partir do desfecho dos rounds |
| `elo.py` | força dos times (Elo) antes de cada jogo, só com jogos anteriores |
| `features.py` | listas de variáveis do modelo e o filtro de agentes raros (ajustado só no treino) |
| `plots.py` | estilo e paleta dos gráficos, salvamento das figuras e IC de Wilson |

## Ferramentas

Python, uv, JupyterLab, pandas, NumPy, SciPy, statsmodels, scikit-learn, matplotlib, seaborn,
Plotly, RISE/nbconvert e a API do Kaggle.
