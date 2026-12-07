# Fatores pré-partida e o vencedor dos mapas no VCT 2026

**Trabalho prático: Fundamentos da Ciência dos Dados**

Pedro Henrique Glesse Baumhardt · Ciência da Computação

---

## Resumo

Este trabalho investiga se fatores conhecidos **antes** de um mapa de Valorant profissional
estão associados ao vencedor:

- o mapa;
- quem o escolheu no draft;
- o lado inicial (ataque ou defesa);
- a composição de agentes de cada time.

A base são os 1.582 jogos de mapa do circuito oficial (VCT) de 2026, raspados do vlr.gg e
publicados no Kaggle. Na preparação foram encontrados e corrigidos erros da própria base. O mais
importante: as colunas de placar "por lado" são, na verdade, placar por tempo. O lado inicial foi
reconstruído a partir do desfecho de cada round, com 100% de concordância com uma fonte
independente.

Resultados:

- Quem escolhe o mapa vence **53,4%** dos jogos (teste binomial, p = 0,015). O efeito é muito
  pequeno e a evidência é moderada.
- O lado inicial não tem efeito (50,7%, p = 0,58).
- Nenhum agente mostra associação com a vitória depois da correção para múltiplos testes.
- Todas as composições observadas são estruturalmente viáveis.
- Nenhum modelo supera o acaso com segurança no teste, que cobre o fim da temporada. O melhor
  resultado é o da força dos times (Elo) sozinha, com ROC-AUC de 0,551 e IC que inclui 0,5. Os
  fatores pré-partida não acrescentam nada ao Elo.

Conclusão: no nível profissional, os fatores pré-partida estudados pesam pouco no resultado.

---

## 1. Definição do problema

### 1.1 Contexto
Valorant é um jogo de tiro tático em que dois times de cinco jogadores se enfrentam num mapa.
Um time ataca (tenta plantar a *spike*) e o outro defende. Os lados se invertem depois do 12º
round, e vence quem chega primeiro a 13 rounds, com prorrogação em caso de 12-12. Cada jogador
controla um **agente**, e cada agente pertence a uma de quatro funções: duelista, iniciador,
controlador ou sentinela.

No circuito profissional (**VCT**), as partidas são séries melhor de 3 (BO3) ou de 5 (BO5). Antes
da série há um **draft**: os times banem e escolhem mapas, e o mapa que sobra é o *decider*.
Antes de cada mapa, cada time escolhe sua composição de cinco agentes.

### 1.2 Objetivo e perguntas
Objetivo: verificar se fatores definidos **antes** do início de um mapa influenciam quem o vence.

| | Pergunta |
|---|---|
| **P1** | O lado é favorecido de forma diferente em cada mapa? Começar no ataque ou na defesa muda a chance de vencer? |
| **P2** | Quem escolheu o mapa no draft vence mais? |
| **P3** | A presença de certos agentes, ou a distribuição de funções, está associada à vitória? |
| **P4** | Um modelo só com informações pré-partida prevê o vencedor melhor que referências simples? |

**Variável a predizer:** `team_a_win`, que indica se o time A (sorteado) venceu o mapa.

---

## 2. Base de dados

### 2.1 Origem
- **Nome:** *Valorant Champion Tour 2021–2026 Data*. No Kaggle, o identificador ainda diz
  "2021-2023".
- **Link:** <https://www.kaggle.com/datasets/ryanluong1/valorant-champion-tour-2021-2023-data>
- **Coleta:** raspagem do site de estatísticas vlr.gg, com todas as partidas oficiais do VCT.
- **Versão usada:** última atualização em 06/12/2026, baixada em 07/12/2026 (registrado em
  `data/raw/download_info.json`). As tabelas de 2026 são idênticas às da versão anterior, de
  24/11/2026.
- **Recorte:** apenas a temporada **2026**. Temporadas diferentes têm balanceamento, agentes e
  mapas diferentes, e misturá-las confundiria os efeitos estudados. A temporada tem 15 torneios
  em seis etapas: Kickoff, Masters Santiago, Stage 1, Masters London, Stage 2 e Champions.

### 2.2 Tabelas usadas

| Tabela | Linhas | Uso |
|---|---|---|
| `maps_scores` | 1.588 | placar de cada jogo de mapa (tabela-base) |
| `teams_picked_agents` | 3.164 | os 5 agentes de cada time em cada jogo |
| `draft_phase` | 3.732 | bans e picks de mapa |
| `win_loss_methods_round_number` | 67.428 | como cada round terminou (usada para obter o lado inicial) |
| `player_loadouts` | 100.890 | lado de cada jogador por round, só para ~30% dos jogos (validação) |
| `scores`, `tournaments_stages_matches_games_ids`, `teams_ids` | 622 / 1.934 / 63 | séries, identificadores e nomes oficiais |
| `maps_stats`, `agents_pick_rates` | 1.600 / 48.000 | tabelas agregadas, usadas na exploração |

### 2.3 Base analítica
Depois da preparação (Seção 3), a base tem **1.582 jogos de mapa**, de **622 séries**, entre
**63 times**, em **12 mapas**, com **29 agentes** e **546 composições distintas**.

---

## 3. Qualidade e pré-processamento dos dados

Cada tabela foi verificada quanto a faltantes, duplicatas, consistência entre tabelas e
necessidade de transformação. Quando um tratamento não foi necessário, a evidência está
registrada no notebook 2.

### 3.1 Valores faltantes
- **Placar de prorrogação** (1.422 jogos, 89,6%): faltante **estrutural**, porque o jogo não foi
  para a prorrogação. A conferência mostrou que os 166 jogos com prorrogação têm o campo
  preenchido e nenhum jogo sem prorrogação tem. **Decisão:** preencher com 0.
- **Duração** (44 jogos, 2,8%): é um desfecho, não um preditor. **Decisão:** manter como faltante.
- As demais tabelas usadas não têm faltantes relevantes.

### 3.2 Duplicatas
Nenhuma duplicata exata. Na chave lógica (série + mapa), a única repetição está no draft: numa
série, o mesmo mapa aparece banido pelos dois times, o que é impossível. **Decisão:** manter a
linha, porque o projeto usa só os *picks*, e os picks dessa série estão corretos.

### 3.3 Inconsistências encontradas e corrigidas
1. **Rótulos trocados no placar.** As colunas *Attacker Score* e *Defender Score* do
   `maps_scores` deveriam conter os rounds vencidos em cada lado. Ao compará-las com a contagem
   round a round, verificou-se **100% de concordância com o placar do 1º e do 2º tempo**, não com
   o lado. **Decisão:** renomear para `h1`/`h2`.
2. **Nome de time.** A NRG aparece como "Mega Minors" nas colunas de time de 99 jogos, embora o
   nome da série diga "NRG". **Decisão:** padronizar para "NRG". Depois disso, todas as tabelas
   usam os 63 nomes oficiais.
3. **Jogos sem composição.** 6 jogos (Stage 2, fase de grupos) não aparecem em
   `teams_picked_agents`. **Decisão:** ficam fora da base analítica, que passa de 1.588 para
   1.582 jogos.
4. **Mapas sem placar.** Os 346 mapas listados nos identificadores mas sem placar são mapas
   **não disputados** (a série já estava decidida, ex.: 2-0 num BO3). Isso foi conferido série a
   série. Não são faltantes.

Verificações sem problema: todos os placares são válidos (13 com o perdedor tendo no máximo 11,
ou vitória por 2 na prorrogação), não há empates, cada time tem 5 agentes distintos em cada jogo
e o vencedor é o mesmo nas diferentes tabelas.

### 3.4 Reconstrução do lado inicial
A forma como um round termina revela o lado dos dois times:

- spike detonada: o vencedor atacava;
- spike desarmada ou tempo esgotado sem plant: o vencedor defendia;
- eliminação: não revela o lado.

Como os lados se invertem no round 13, qualquer round não decidido por eliminação revela o lado
inicial. O método obteve o lado de **1.581 dos 1.582 jogos** (em média 7 rounds informativos por
time). Validado contra `player_loadouts`, que registra o lado de cada jogador em parte dos
jogos, deu **100% de concordância em 956 casos**.

A mesma reconstrução reproduz as taxas de vitória por lado da tabela agregada `maps_stats` com
diferença menor que 0,3 ponto percentual em todos os mapas. Isso confirma que os rótulos daquela
tabela estão corretos.

### 3.5 Transformações e tabela analítica
- Colunas padronizadas em `snake_case`, duração convertida para segundos e percentuais para
  número.
- **Ordem temporal:** a base não tem datas. Entre as etapas da temporada, as medianas do
  `game_id` do vlr.gg crescem com o tempo. Dentro dos torneios, porém, o `game_id` não serve: ele
  mostra quando a página do jogo foi criada, e o site cria cada chave de uma vez. Por isso os
  playoffs do Masters London têm IDs menores que o Swiss Stage, e a Grand Final de cada chave tem
  ID menor que a chave de baixo. A ordem usada é **(etapa, fase, rodada da chave, `game_id`)**:
  cada rodada recebe um número maior que o das rodadas de onde vêm seus times, e o `game_id` só
  desempata jogos da mesma rodada. Validação: ordenando só pelo `game_id`, 12 séries apareciam
  depois da eliminação do próprio time. Com a nova ordem, nenhuma.
- **Função dos agentes:** tabela montada a partir do site oficial do jogo. Miks (lançado em
  18/03/2026) é controlador.
- **Uma linha por jogo, com o time A sorteado** (semente 42). Na tabela por time, cada jogo
  aparece duas vezes, uma como vitória e outra como derrota, o que duplica a informação e quebra
  a independência das observações. O sorteio evita que "time A" carregue o viés da ordem de
  listagem do site. Depois do sorteio, o time A venceu 48,4% dos jogos.
- **Variáveis pré-partida:**
  - mapa;
  - `a_picked_map` (Sim / Não / Decider);
  - lado inicial de A;
  - `agent_<X>`: +1 se só A tem o agente X, −1 se só B tem, 0 caso contrário;
  - diferença no número de agentes de cada função.
- **Variáveis de desfecho** (usadas só na descrição): placar, margem, rounds jogados, prorrogação
  e duração.

---

## 4. Análise descritiva e exploratória

### 4.1 Tipos de variáveis
São variáveis categóricas nominais (mapa, escolha do mapa, lado inicial), discretas (diferenças
de agentes e funções, placar, rounds), contínuas (duração) e o alvo binário. Os identificadores
de torneio e série servem só como chave e para ordenar os jogos.

### 4.2 Medidas descritivas

**Tabela 1.** Variáveis de desfecho.

| Variável | Média | Desvio padrão | Mín. | Q1 | Mediana | Q3 | Máx. |
|---|---|---|---|---|---|---|---|
| Margem de vitória (rounds) | 5,2 | 2,8 | 2 | 3 | 5 | 7 | 13 |
| Rounds jogados | 21,2 | 3,6 | 13 | 19 | 21 | 23 | 38 |
| Duração (min) | 51,3 | 11,2 | 27,4 | 43,2 | 50,3 | 58,0 | 94,4 |

- Frequências: 91% dos jogos são de séries BO3 e 10,4% foram para a prorrogação.
- 17,8% são *deciders*. Nos outros 82,2%, um dos times escolheu o mapa.
- O map pool é desigual: Split (242 jogos), Haven (227) e Lotus (203) somam 42%. Fracture (57) e
  Corrode (45) ficaram parte do ano fora da rotação.

### 4.3 Mapas e lados (P1)

![Figura 1](figures/f01_jogos_por_mapa.png)

**Figura 1.** Jogos por mapa.

![Figura 2](figures/f02_vantagem_ataque_por_mapa.png)

**Figura 2.** Vantagem do ataque em rounds (% de rounds vencidos pelo ataque − 50), por mapa.

Em **rounds**, o lado favorecido muda de mapa para mapa. O ataque leva vantagem em Fracture
(+4,1 p.p.), Abyss e Bind, e a defesa em Ascent (−3,1 p.p.), Sunset e Pearl.

![Figura 3](figures/f03_vitoria_comecou_defesa_por_mapa.png)

**Figura 3.** Jogos vencidos por quem começou na defesa, por mapa (IC 95% de Wilson).

Em **jogos**, começar na defesa dá praticamente 50% (50,7%, IC 48,3–53,2%). Por mapa, as taxas
vão de 42% (Corrode) a 60% (Fracture), mas **todos** os intervalos de confiança cruzam 50%, e os
extremos são os mapas com menos jogos.

### 4.4 Escolha do mapa (P2)

![Figura 4](figures/f04_vitoria_quem_escolheu.png)

**Figura 4.** Jogos vencidos por quem escolheu o mapa (IC 95%).

No geral, quem escolheu o mapa vence **53,4%** (IC 50,7–56,1%), com o intervalo todo acima de 50%.
Por mapa, os intervalos são largos.

### 4.5 Composições (P3)

![Figura 5](figures/f05_viabilidade_composicoes.png)

**Figura 5.** Distribuição de funções nas composições.

**Escopo do estudo.** As 3.164 composições (time × jogo) se concentram em apenas **9 padrões de
funções**:

- os três mais comuns somam 78%: 2 duelistas / 1 iniciador / 1 controlador / 1 sentinela
  (37,4%), 2/1/2/0 (24,3%) e 1/1/2/1 (16,5%);
- **nenhuma** composição joga sem controlador ou sem iniciador;
- padrões atípicos (3 duelistas, ou 0 duelistas com 3 sentinelas) são 14 casos (0,44%).

As composições profissionais são todas **minimamente viáveis**. O estudo compara, portanto,
diferenças finas entre composições competitivas, e não composições boas contra ruins.

![Figura 6](figures/f06_taxa_escolha_agente_mapa.png)

**Figura 6.** Taxa de escolha dos agentes por mapa (%).

O meta depende do mapa e nenhum agente é universal. O Omen, o mais escolhido (64% das
composições), está em ~99% das composições de Lotus e Sunset e praticamente não aparece em Bind,
Fracture e Pearl, onde o Brimstone ou o Astra ocupam seu lugar. Os controladores, em especial,
são especialistas de mapa.

![Figura 7](figures/f07_vitoria_por_agente.png)

**Figura 7.** Vitória do time que tem o agente quando o adversário não tem (IC 95%).

Considerando só os jogos em que **apenas um** time tem o agente (quando os dois têm, o efeito se
anula), quase todos os intervalos cruzam 50%. Só o Chamber (57,6%) fica com o intervalo todo
acima.

![Figura 8](figures/f08_vitoria_por_funcao.png)

**Figura 8.** Vitória por número de controladores e de sentinelas.

![Figura 9](figures/f09_evolucao_meta.png)

**Figura 9.** Taxa de escolha dos 6 agentes mais usados por etapa da temporada.

O meta muda ao longo do ano. Por exemplo, o Neon passa de 27% no Kickoff para 79% na Stage 1,
cai para 32% no Masters London e volta a 62% na Stage 2. Isso justifica a separação temporal no
modelo (Seção 7).

### 4.6 Desfecho e associações

![Figura 10](figures/f10_distribuicoes_desfecho.png)

**Figura 10.** Distribuição da margem de vitória e da duração.

**Tabela 2.** Associação entre fatores pré-partida e a vitória do time A.

| Fator | Medida | Valor |
|---|---|---|
| Escolha do mapa | V de Cramér | 0,061 |
| Lado inicial | V de Cramér | 0,015 |
| Diferença de duelistas / iniciadores / controladores / sentinelas | correlação ponto-bisserial | 0,035 / −0,066 / −0,033 / 0,037 |

Todas as associações são fracas. Isso é coerente com um cenário de times profissionais e
composições competitivas.

---

## 5. Detecção de outliers

**Métodos.** Foram usados dois métodos:

- a regra do IQR de Tukey (fora de Q1 − 1,5·IQR ou Q3 + 1,5·IQR), que não supõe normalidade;
- o z-score robusto pela mediana e pelo MAD (|z| > 3,5), que não é distorcido pelos próprios
  outliers.

**Tabela 3.** Valores atípicos por variável.

| Variável | Limites (IQR) | Atípicos IQR | Atípicos MAD |
|---|---|---|---|
| Margem de vitória (rounds) | −3 a 13 | 0 | 0 |
| Rounds jogados | 13 a 29 | 49 | 23 |
| Duração (min) | 20,9 a 80,2 | 23 | 1 |
| Tempo médio por round (s) | 91,4 a 194,7 | 51 | 57 |

![Figura 11](figures/f11_boxplots_outliers.png)

**Figura 11.** Boxplots com os atípicos (IQR) destacados.

![Figura 12](figures/f12_duracao_vs_rounds.png)

**Figura 12.** Duração × rounds jogados.

**Inspeção:**
- Os 49 atípicos de rounds jogados são **todos prorrogações** válidas (de 16-14 a 20-18).
- A duração cresce com o número de rounds (r = 0,73). O tempo por round varia de 1,7 a 4,6 min.
  Os valores altos são compatíveis com pausas técnicas e táticas, comuns no cenário
  profissional, e nenhum é fisicamente impossível.
- Entre as categorias raras, cinco agentes foram usados menos de 30 vezes (Iso, Gekko, Reyna,
  Miks e Clove).

**Decisões:**
- **Nenhum registro foi excluído e nenhuma transformação foi aplicada.** Os atípicos são jogos
  reais, e removê-los tiraria justamente os jogos mais disputados.
- A duração é descrita pela mediana e pelo IQR, que são robustos.
- No modelo, os agentes raros são descartados por um corte de frequência calculado só no
  treino.

**Efeito:** sem os 105 jogos atípicos, a duração mediana passa de 50,3 para 49,4 min e a vitória
de quem escolhe o mapa de 53,4% para 53,7%. As conclusões não mudam.

---

## 6. Testes de hipóteses

**Decisões gerais:**
- α = 0,05 em todos os testes.
- Todos os testes são **bilaterais**, porque a exploração foi feita antes dos testes. Escolher o
  sentido depois de ver os dados inflaria a chance de falso positivo.
- A unidade é o jogo, nunca o round, porque rounds do mesmo jogo não são independentes.

### 6.1 T1 (principal): vantagem de escolher o mapa
- **H0:** p(vitória | escolheu o mapa) = 0,5. **H1:** p ≠ 0,5.
- **Teste:** binomial exato. Cada jogo com mapa escolhido é um ensaio binário comparado com uma
  proporção de referência. Os *deciders* ficam fora.
- **Pressupostos:**
  - resultado binário;
  - teste exato, que dispensa aproximação normal;
  - independência entre jogos. A dependência dentro de uma série puxa o resultado para 50%,
    contra H1, e foi tratada com um teste de robustez.
- **Resultado:** 695 vitórias em 1.301 jogos (**53,4%**), IC 95% de 50,7% a 56,1%,
  **p = 0,015**. **H0 rejeitada.** O efeito é muito pequeno (h de Cohen = 0,07, abaixo de 0,2,
  valor que Cohen chama de efeito pequeno), cerca de 3 vitórias a mais a cada 100 jogos.
- **Robustez:** usando só o 1º mapa de cada série (uma observação independente por série), quem
  escolheu venceu 52,1% (324/622), p = 0,32. A direção é a mesma, sem significância. Para ter 80%
  de poder contra um efeito de 53,4% seriam necessárias ~1.700 observações independentes.
- **Interpretação:** há evidência **moderada** de uma vantagem **pequena** para quem escolhe o
  mapa. É uma associação: o time escolhe o mapa em que já é mais forte.

### 6.2 T2: lado inicial
- **T2a.** H0: p(vitória | começou na defesa) = 0,5. Teste binomial exato. Resultado: 802/1.581
  (50,7%), IC 48,3–53,2%, **p = 0,58**. **H0 não rejeitada.**
- **T2b.** H0: a vitória de quem começa na defesa é independente do mapa. Teste qui-quadrado de
  independência numa tabela 12 × 2. Pressuposto atendido: a menor frequência esperada é 22,2,
  acima de 5. Resultado: χ² = 12,46, gl = 11, **p = 0,33**, V de Cramér = 0,09. **H0 não
  rejeitada.**
- **Interpretação:** o lado inicial não muda a chance de vencer, nem em geral nem por mapa. Os
  dois times jogam os dois lados, então a vantagem de lado em rounds (Figura 2) se compensa ao
  longo do jogo.

### 6.3 T3: agentes (comparações múltiplas)
Para os 20 agentes com pelo menos 100 jogos em que só um time os usou:

- **H0:** p(vitória do time com o agente) = 0,5;
- **teste:** binomial exato por agente;
- **correção de Holm**, porque com 20 testes a α = 0,05 a chance de ao menos um falso positivo
  seria de ~64%.

**Tabela 4.** Os cinco menores p-valores do T3.

| Agente | Jogos | Vitória | p | p (Holm) |
|---|---|---|---|---|
| Chamber | 387 | 57,6% | 0,003 | 0,063 |
| Astra | 289 | 44,3% | 0,060 | 1,000 |
| Vyse | 255 | 43,9% | 0,060 | 1,000 |
| Tejo | 147 | 42,2% | 0,069 | 1,000 |
| Harbor | 126 | 57,9% | 0,090 | 1,000 |

**Interpretação:** sem correção, o Chamber seria "significativo". Com a correção de Holm,
**nenhum agente é**. Entre composições viáveis, não há evidência de agente decisivo. O Chamber
fica como hipótese para estudos com mais dados.

![Figura 13](figures/f13_resumo_testes.png)

**Figura 13.** Resumo dos testes de hipóteses (taxa de vitória e IC 95%).

---

## 7. Aplicação de machine learning

### 7.1 Formulação
- **Abordagem:** supervisionada, com classificação binária do vencedor do mapa (`team_a_win`).
- **Variáveis:** só informações conhecidas antes do mapa: mapa, escolha do mapa, lado inicial,
  agentes (−1/0/+1) e diferenças de funções.
- **Força do time (Elo) como controle.** Um protótipo só com essas variáveis ficou no nível do
  acaso, então incluí a **diferença de Elo** entre os times. O Elo de cada time começa em
  1.500 e é atualizado depois de cada mapa (K = 32), usando **só jogos anteriores**. A pergunta
  passa a ser: os fatores pré-partida acrescentam algo além da força dos times?

### 7.2 Separação temporal e prevenção de vazamento
- **Treino:** as primeiras ~80% das séries, com 1.264 jogos (498 séries).
- **Teste:** as últimas ~20%, com 318 jogos (124 séries): playoffs da Stage 2 das quatro regiões
  e Champions, ou seja, o fim da temporada.
- Séries inteiras ficam no mesmo conjunto. O time A venceu 48,1% no treino e 49,4% no teste.
- Todo pré-processamento que aprende com os dados fica dentro de um `Pipeline` do scikit-learn,
  ajustado só no treino:
  - one-hot nas variáveis categóricas;
  - padronização nas numéricas;
  - descarte dos agentes com menos de 30 jogos (Clove, Gekko, Iso, Miks e Reyna).
- Hiperparâmetros escolhidos por validação cruzada temporal (`TimeSeriesSplit`, 5 dobras) dentro
  do treino, com a ROC-AUC como métrica.

### 7.3 Modelos e referências
- **Regressão logística (L2):** interpretável e adequada ao tamanho da amostra. C = 0,003, AUC
  0,579 na validação cruzada.
- **Gradient Boosting (HistGradientBoosting):** captura interações. Profundidade 2, taxa 0,03,
  100 árvores, sem regularização L2, AUC 0,581 na validação cruzada.
- **Referências:**
  - classe majoritária;
  - regra "quem escolheu o mapa vence";
  - logística só com o Elo.

O modelo principal foi escolhido pela validação cruzada, não pelo teste: o Gradient Boosting, com
0,581 contra 0,579 da logística. A diferença é mínima, então na validação cruzada os dois
empatam. A regra foi mantida porque escolher o modelo pelo resultado no teste deixaria a
avaliação otimista.

### 7.4 Resultados no teste

**Tabela 5.** Métricas no conjunto de teste (318 jogos; IC 95% por bootstrap com 1.000
reamostragens).

| Modelo | ROC-AUC (IC 95%) | Acurácia | Log-loss | Brier |
|---|---|---|---|---|
| Classe majoritária | 0,500 | 50,6% | 0,693 | 0,250 |
| Regra: quem escolheu vence | 0,503 (0,442–0,562) | 51,3% | 0,696 | 0,251 |
| Só Elo | 0,551 (0,489–0,619) | 52,5% | 0,691 | 0,249 |
| Regressão logística | 0,540 (0,477–0,602) | 52,8% | 0,690 | 0,249 |
| **Gradient Boosting** (modelo principal) | **0,516 (0,450–0,583)** | **53,8%** | **0,698** | **0,252** |

![Figura 14](figures/f14_curvas_roc.png)

**Figura 14.** Curvas ROC no teste.

![Figura 15](figures/f15_calibracao.png)

**Figura 15.** Calibração das probabilidades no teste.

- **Matriz de confusão do modelo principal:** 88 derrotas e 83 vitórias de A previstas
  corretamente, 73 falsos positivos e 74 falsos negativos. Precisão e revocação de 0,53: o modelo
  erra quase tanto quanto acerta nas duas classes.
- **Calibração:** as probabilidades do Gradient Boosting vão de ~0,40 a ~0,60, mas a frequência
  observada não acompanha a diagonal. Na faixa de ~0,40 o time A venceu mais da metade dos jogos,
  e na de ~0,60 venceu metade. As probabilidades não têm valor preditivo claro no teste.

### 7.5 Ablação e interpretação

**Tabela 6.** ROC-AUC da regressão logística por grupo de variáveis.

| Variáveis | AUC validação cruzada | AUC teste (IC 95%) |
|---|---|---|
| Só fatores pré-partida (sem Elo) | 0,548 | 0,493 (0,432–0,555) |
| Elo | 0,579 | 0,551 (0,489–0,619) |
| Elo + mapa + escolha | 0,584 | 0,538 (0,475–0,604) |
| Elo + mapa + escolha + lado | 0,583 | 0,536 (0,477–0,602) |
| Elo + todos os fatores (agentes e funções) | 0,579 | 0,540 (0,477–0,602) |

![Figura 16](figures/f16_ablacao.png)

**Figura 16.** Ablação.

![Figura 17](figures/f17_importancia_permutacao.png)

**Figura 17.** Importância por permutação no teste.

- **Importância por permutação (Gradient Boosting):** as maiores quedas de AUC são as do Chamber
  (0,016) e da diferença de Elo (0,012), mas o desvio entre as repetições é do tamanho do efeito
  (±0,023 no Elo). Na logística, a diferença de Elo tem o maior coeficiente (odds ratio de 1,13
  por desvio padrão). As demais variáveis têm efeitos pequenos.
- **Análise de erros:** a acurácia vai de 43% (China) a 61% (EMEA) entre os torneios e não cresce
  com a diferença de Elo (57,5% quando é pequena e 53,8% quando é grande).

**Conclusão do modelo:**
- só com fatores pré-partida, o modelo não supera o acaso (AUC de 0,493);
- o Elo sozinho tem a maior AUC no teste (0,551), mas o IC já inclui 0,5. No fim da temporada,
  a força medida pelo Elo dá só um sinal fraco;
- acrescentar os fatores pré-partida ao Elo não melhora a previsão: a AUC vai de 0,551 para
  0,540, dentro da incerteza;
- o Gradient Boosting, modelo principal pela validação cruzada, ficou abaixo da logística e do
  Elo no teste. Com sinal fraco e ~1.300 jogos de treino, modelar interações mais ajusta ruído do
  que ajuda.

---

## 8. Discussão e conclusão

### 8.1 Respostas às perguntas
- **P1 (lado):** o lado favorecido em rounds varia por mapa, mas **começar** no ataque ou na
  defesa não muda a chance de vencer o jogo, nem no geral nem por mapa.
- **P2 (escolha do mapa):** quem escolhe vence ~53%. A vantagem é pequena, estatisticamente
  significativa no teste principal e não confirmada no recorte mais restrito. A evidência é
  moderada.
- **P3 (composição):** todas as composições profissionais são viáveis, com só 9 padrões de
  funções e nenhuma sem controlador ou sem iniciador. Nenhum agente mostra associação com a
  vitória depois da correção para múltiplos testes.
- **P4 (predição):** com o que se sabe antes do mapa, nenhum modelo supera o acaso com segurança
  no fim da temporada. O melhor resultado é o do Elo sozinho (AUC de 0,551, IC de 0,489 a 0,619),
  e os fatores pré-partida não acrescentam nada a ele.

**Mensagem central:** no nível profissional, os fatores pré-partida estudados pesam **pouco**
no resultado. O desfecho depende principalmente da execução dentro do jogo.

### 8.2 Limitações
- **Associação, não causalidade.** Os times escolhem mapas e composições em que já são bons,
  então o efeito do fator se mistura com o do time.
- **Uma temporada.** Com ~1,6 mil jogos, efeitos pequenos (como o do T1) ficam no limite do
  detectável. Também há patches e rotação de mapas dentro do ano.
- **Elo calculado do zero em 2026.** No início da temporada ele ainda não informa muito.
- **Sem datas.** A ordem dos jogos foi reconstruída pela etapa, pela fase e pela rodada da chave.
  Ela respeita a sequência de jogos de cada time, mas jogos de regiões diferentes na mesma rodada
  são tratados como simultâneos.
- **Teste pequeno.** Com 318 jogos, o IC da AUC tem cerca de ±0,06. Diferenças entre modelos
  menores que isso não são confiáveis.
- **Dados de terceiros (vlr.gg).** Foram encontrados erros de raspagem. Os detectados foram
  corrigidos, mas outros podem existir.

### 8.3 Aplicações e melhorias
- **Aplicação:** apoio a analistas na preparação do draft, quantificando quanto vale escolher um
  mapa e mostrando que composições "do meta" não garantem vantagem.
- **Melhorias:**
  - incluir mais temporadas, com controle de patch, para ganhar poder estatístico;
  - usar dados round a round (economia, primeiros abates) para estudar a execução;
  - testar modelos hierárquicos por time.

---

## 9. Reprodutibilidade, fontes e ferramentas

- **Código:** notebooks 1 a 8 em `notebooks/`, executados em ordem. O pacote local `src/vct/`
  reúne a configuração e as funções compartilhadas. Instruções no `README.md` (`uv sync`, depois
  os notebooks). O notebook 7 também salva o modelo principal treinado em
  `reports/results/modelo_principal.joblib`.
- **Snapshot para a apresentação:** a pasta `Apresentacao-pre-pronta/` guarda uma cópia fixa,
  tirada em 07/12/2026, dos slides (HTML que abre sem internet e PDF), das figuras e do modelo
  principal, com um notebook curto que carrega o modelo e faz uma previsão. Ela existe só como
  backup caso não seja possível executar os notebooks na hora da apresentação e **não se
  atualiza sozinha**. A forma correta de reproduzir os resultados deste relatório é executar os
  notebooks 1 a 7 em ordem.
- **Fontes:**
  - base do Kaggle (link na Seção 2);
  - vlr.gg (origem dos dados);
  - site oficial de Valorant (funções dos agentes);
  - notícias do lançamento do agente Miks (GosuGamers, Dot Esports).
- **Ferramentas:** Python 3.14, uv, JupyterLab, pandas, NumPy, SciPy, statsmodels, scikit-learn,
  matplotlib, seaborn, Plotly, RISE/nbconvert e a API do Kaggle.
