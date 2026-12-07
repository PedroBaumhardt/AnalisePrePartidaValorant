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
- Versão usada: última atualização em 06/12/2026, baixada em 07/12/2026. O notebook 1 registra
  essas datas em `data/raw/download_info.json`. As tabelas de 2026 são idênticas às da versão
  anterior (24/11/2026).
- O notebook 1 sempre baixa a versão **mais recente** do Kaggle. Se a base tiver sido atualizada
  depois de 06/12/2026, as contagens podem mudar. Os números escritos no relatório e nos textos
  dos slides são os da versão acima.

## Como executar

### 1. Pré-requisitos
- [uv](https://docs.astral.sh/uv/) instalado.
- Acesso à internet. A base é pública, e o pacote `kaggle` (versão 2.x) baixa sem login. Ao
  ser importado, ele imprime um aviso de autenticação que pode ser ignorado.
- Se o Kaggle passar a exigir login: rodar `uv run kaggle auth login`, ou gerar um token em
  *Settings → API → Generate New Token* e salvá-lo em `~/.kaggle/access_token` (ou na variável
  `KAGGLE_API_TOKEN`).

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
| `notebooks/3-Tabela-analitica.ipynb` | Tabelas analíticas: uma linha por jogo de mapa (`games.csv`) e uma por time em cada jogo (`team_games.csv`) |
| `notebooks/4-Analise-exploratoria.ipynb` | Análise descritiva e exploratória |
| `notebooks/5-Outliers.ipynb` | Detecção e tratamento de outliers |
| `notebooks/6-Testes-de-hipoteses.ipynb` | Testes de hipóteses |
| `notebooks/7-Modelagem.ipynb` | Modelo supervisionado. A última célula salva o modelo principal treinado em `reports/results/modelo_principal.joblib` |
| `notebooks/8-Apresentacao.ipynb` | Apresentação (slides) |

Para executar tudo pela linha de comando:
```bash
uv run jupyter nbconvert --execute --to notebook --inplace notebooks/*.ipynb
```

### 4. Apresentação
A apresentação é o próprio `notebooks/8-Apresentacao.ipynb`, com gráficos interativos em Plotly.
O tipo de cada slide (*Slide*, *Skip* etc.) fica nos metadados das células e pode ser
alterado em *Property Inspector → Slide Type* no JupyterLab. O notebook não recalcula nada: ele
lê as saídas dos notebooks 2, 3, 6 e 7 (`data/interim/`, `data/processed/` e `reports/results/`).
Por isso, os notebooks 1 a 7 precisam ter sido executados antes.

- **Ao vivo, no JupyterLab:** abrir o notebook, executar todas as células (*Run → Run All Cells*)
  e apertar `Alt+R` ou o botão do RISE na barra do notebook. A tela cheia fica em
  *View → Full screen slideshow*. O RISE vem da extensão `jupyterlab-rise`, instalada pelo
  `uv sync`. O JupyterLab sozinho não apresenta slides.
- **Arquivo HTML:** gerado pelo exportador de slides do `nbconvert`. `--no-input` esconde o código.
  ```bash
  uv run jupyter nbconvert --to slides --no-input notebooks/8-Apresentacao.ipynb --output-dir reports/ --output apresentacao
  ```
  O resultado, `reports/apresentacao.slides.html`, abre em qualquer navegador, sem Python.
  O plotly.js vai embutido no arquivo (cerca de 5 MB), mas o reveal.js, que monta os slides, é
  carregado da internet. Sem conexão, os slides não abrem. Para uma versão que funciona offline,
  use a pasta `Apresentacao-pre-pronta/` (abaixo).

### 5. Apresentação pré-pronta (backup)
A pasta `Apresentacao-pre-pronta/` é um **snapshot**: uma cópia fixa da apresentação e do modelo,
tirada em 07/12/2026, para o caso de não dar para executar os notebooks na hora. Ela é versionada
e não depende de `data/`. **Não é a forma de reproduzir o trabalho:** para isso, execute os
notebooks 1 a 7 em ordem (seção 3).

| Arquivo | Conteúdo |
|---|---|
| `apresentacao.slides.html` | os slides do notebook 8, com os gráficos interativos. Abre no navegador **sem internet**, porque o reveal.js, o jQuery e as fontes estão em `lib/` |
| `lib/` | bibliotecas e fontes usadas pelo HTML. Precisa ficar junto dele |
| `apresentacao.pdf` | os mesmos slides em PDF, com gráficos estáticos |
| `figuras/` | cópia das Figuras 1–17 do relatório |
| `modelo_principal.joblib` | cópia do modelo principal (Gradient Boosting) treinado no notebook 7, com a lista de variáveis, o Elo final de cada time e os jogos do teste |
| `usando-o-modelo.ipynb` | notebook curto que carrega o modelo e prevê o vencedor de um jogo a partir dos times, do mapa, de quem o escolheu, do lado inicial e das composições |

- O notebook `usando-o-modelo.ipynb` precisa do ambiente do projeto (`uv sync`), porque o modelo
  usa o filtro de agentes raros do pacote `vct`. Abra pelo `uv run jupyter lab` na raiz.
- Por ser um snapshot, se os notebooks forem executados de novo e os resultados mudarem, a pasta
  não se atualiza sozinha. Para refazê-la:
  1. exportar o HTML (seção 4) e copiá-lo para a pasta, trocando os endereços da internet
     (`https://unpkg.com/reveal.js@4.0.2/...` e `https://cdnjs.cloudflare.com/...`) pelos
     arquivos de `lib/`;
  2. gerar o PDF abrindo o HTML com `?print-pdf` no fim do endereço e imprimindo em PDF pelo
     navegador;
  3. copiar `reports/figures/*.png` e `reports/results/modelo_principal.joblib`.

### 6. Relatório técnico
- **`reports/relatorio.pdf`:** versão para leitura, com as 17 figuras já embutidas. Abre sem
  executar nada. É um snapshot do `.md` gerado em 07/12/2026: se o relatório for alterado, o PDF
  precisa ser gerado de novo.
- **`reports/relatorio.md`:** o texto-fonte. As figuras dele ficam em `reports/figures/` e não vão
  para o git: são geradas pelos notebooks 4 a 7. Rode os notebooks antes de abrir o `.md`, senão
  as imagens aparecem quebradas.

## Estrutura

```
data/raw/            base baixada (não versionada)
data/active/         tabelas de 2026 usadas no projeto (não versionada)
data/interim/        tabelas limpas, saída do notebook 2 (não versionada)
data/processed/      tabelas analíticas games.csv e team_games.csv (não versionada)
notebooks/           análises, na ordem de execução
src/vct/             configuração e funções compartilhadas (ver abaixo)
reports/figures/     Figuras 1–17 do relatório, geradas pelos notebooks 4 a 7 (não versionada)
reports/results/     tabelas e métricas geradas (JSON/CSV) e o modelo salvo (não versionada)
reports/relatorio.md relatório técnico (texto-fonte)
reports/relatorio.pdf relatório em PDF, com as figuras (snapshot)
reports/apresentacao.slides.html  slides exportados do notebook 8 (não versionado)
Apresentacao-pre-pronta/  backup: slides offline, PDF, figuras, modelo e notebook de teste
elo.md               explicação do cálculo do Elo, com exemplos
```

### Pacote `src/vct`

| Módulo | Conteúdo |
|---|---|
| `config.py` | caminhos, semente (`RANDOM_STATE = 42`), α = 0,05 e ordem cronológica dos jogos (etapa, fase e rodada da chave) |
| `data.py` | leitura das tabelas, colunas em `snake_case`, chave de jogo e conversão de duração |
| `agents.py` | função (Duelista/Iniciador/Controlador/Sentinela) de cada um dos 29 agentes |
| `sides.py` | lado inicial de cada time a partir do desfecho dos rounds |
| `elo.py` | força dos times (Elo) antes de cada jogo, só com jogos anteriores. Explicação do cálculo, com exemplos, em [`elo.md`](elo.md) |
| `features.py` | listas de variáveis do modelo e o filtro de agentes raros (ajustado só no treino) |
| `plots.py` | estilo e paleta dos gráficos, salvamento das figuras e IC de Wilson |

## Ferramentas

Python, uv, JupyterLab, pandas, NumPy, SciPy, statsmodels, scikit-learn, matplotlib, seaborn,
Plotly, RISE/nbconvert e a API do Kaggle.
