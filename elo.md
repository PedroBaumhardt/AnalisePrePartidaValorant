# Como o Elo é calculado

> **Aviso:** por questões de tempo, o cálculo do Elo (a implementação em `src/vct/elo.py` e este
> documento) foi desenvolvido com auxílio de inteligência artificial. A fórmula em si é a do
> sistema Elo clássico, criado por Arpad Elo para o xadrez; as escolhas de aplicação ao trabalho
> (valor inicial, K, atualização por mapa, uso só de jogos anteriores) estão justificadas na
> Seção 4.

> Código: `src/vct/elo.py`. Uso: notebook 7, Seção 7.1. Todos os números abaixo são da base de 2026.

## 1. Para que serve

O Elo é uma **nota de força** de cada time. Ele resume os resultados anteriores num único número:
quem vence sobe, quem perde desce. No modelo, a variável é a **diferença de Elo** entre os times
(`elo_diff = Elo de A − Elo de B`).

Ele entra como **controle**. A pergunta do P4 passa a ser: "os fatores pré-partida acrescentam
algo **além** da força dos times?". Sem o Elo, um efeito de agente ou de escolha do mapa poderia
ser só o reflexo de times fortes usando aquele agente ou escolhendo aquele mapa.

## 2. As três regras

1. **Começo:** todo time começa a temporada com **1.500 pontos**. Um time que ainda não jogou
   também está em 1.500.
2. **Expectativa:** antes de cada jogo de mapa, a chance esperada de A vencer é

   $$E_A = \frac{1}{1 + 10^{(R_B - R_A)/400}}$$

   em que $R_A$ e $R_B$ são os Elos atuais. Com Elos iguais, $E_A = 0{,}5$.
3. **Atualização:** depois do jogo,

   $$R_A^{novo} = R_A + K \cdot (S_A - E_A)$$

   em que $S_A = 1$ se A venceu e $0$ se perdeu, e **K = 32**. O time B recebe exatamente o
   contrário: o que um ganha, o outro perde, e a soma dos pontos não muda.

**Quanto vale uma diferença de Elo:**

| Diferença (A − B) | Chance esperada de A |
|---|---|
| 0 | 50% |
| 50 | 57% |
| 100 | 64% |
| 200 | 76% |
| 400 | 91% |

## 3. Exemplos reais

**Primeiro jogo da temporada (EMEA Kickoff), Karmine Corp × Natus Vincere, Split:**
- Os dois em 1.500, então a expectativa é 50%.
- A NaVi venceu: ganha 32 × (1 − 0,5) = **+16**, e a KC perde 16.
- No jogo seguinte (Haven), a NaVi entra com 1.516 e a KC com 1.484.

**Segundo jogo, NaVi (1.516) × KC (1.484), Haven:**
- Expectativa da NaVi: 1 / (1 + 10^((1.484 − 1.516)/400)) = **54,6%**.
- A NaVi venceu de novo: ganha 32 × (1 − 0,546) = **+14,5**. Ganha menos que no primeiro jogo,
  porque já era favorita.

**Uma zebra no Champions, T1 (1.616) × JD Gaming (1.467), Abyss:**
- Diferença de 149 pontos: expectativa da T1 de **70%**.
- A JDG venceu: a T1 perde 32 × (0 − 0,70) = **−22,5**, e a JDG ganha 22,5. Uma vitória
  inesperada move mais pontos que uma esperada.

## 4. Decisões e por quê

| Decisão | Motivo |
|---|---|
| **Só jogos anteriores** | O Elo de cada jogo é o de **antes** dele (`pre_game_elo`). Usar o resultado do próprio jogo seria vazamento: o modelo "veria" o vencedor. |
| **Ordem cronológica reconstruída** | A base não tem datas. Os jogos são ordenados por etapa, fase e rodada da chave (`config.time_order`). Com a ordem errada, o Elo usaria jogos do "futuro". |
| **Atualiza a cada mapa**, não a cada série | A unidade do trabalho é o jogo de mapa. Uma série 2–1 conta como duas vitórias e uma derrota. |
| **K = 32** | Valor comum quando cada time tem poucos jogos. Cada time jogou em média 50 mapas na temporada (de 4 a 112), então um K menor faria o Elo andar devagar demais. |
| **Começa do zero em 2026** | O recorte é só 2026. Elencos, agentes e mapas mudam entre temporadas. |
| **Sem bônus por margem** | Só importa quem venceu. Usar o placar misturaria desfecho com força. |

## 5. Resultado no fim da temporada

- **Maiores Elos:** LOUD 1.721, 100 Thieves 1.677, LEVIATÁN 1.669, Team Vitality 1.668, NRG 1.642.
- **Menores Elos:** GIANTX 1.381, Team Secret 1.373, PCIFIC Esports 1.330.
- O desvio padrão da diferença de Elo entre os times de um jogo é de **81 pontos**.
- Na temporada toda, o time de maior Elo venceu **55,4%** dos jogos (1.566 jogos com diferença
  diferente de zero).

## 6. Como entra no modelo

- `elo_diff` é padronizado (`StandardScaler`, ajustado só no treino) dentro do pipeline.
- **Só Elo** (logística): AUC de **0,551** no teste, com IC de 0,489 a 0,619. É o melhor
  resultado entre os modelos, mas o intervalo inclui 0,5.
- Na logística com todas as variáveis, o Elo tem o maior coeficiente: odds ratio de **1,13 por
  desvio padrão** (~81 pontos).
- Na ablação, tirar o Elo derruba a AUC para 0,493 (acaso). Acrescentar os fatores pré-partida ao
  Elo não melhora: 0,551 → 0,540.

## 7. Limitações (para responder se perguntarem)

- **Começo frio:** no Kickoff todos estão em 1.500, então o Elo quase não informa no começo do ano.
  Isso pesa pouco no teste, que é o fim da temporada.
- **Regiões separadas:** os times jogam quase só dentro da própria liga. A comparação entre
  regiões depende dos poucos jogos internacionais (Masters e Champions).
- **Jogos simultâneos:** jogos da mesma rodada em regiões diferentes são tratados em sequência, na
  ordem do `game_id`. Como os times não se cruzam, isso não muda o Elo de ninguém.
- **Não vê elenco:** troca de jogador ou de treinador não muda o Elo; só os resultados mudam.

## Perguntas prováveis (uma frase cada)

1. **"Por que não usou ranking oficial ou dinheiro ganho?"** Não existe na base, e o Elo usa só o
   que aconteceu antes de cada jogo, sem vazamento.
2. **"O Elo não é vazamento?"** Não: cada jogo usa o Elo calculado com os jogos **anteriores**.
3. **"Por que K = 32?"** É um valor comum; com ~50 jogos por time, o Elo precisa reagir rápido.
4. **"Se o Elo é o melhor, por que a AUC é só 0,55?"** Mesmo na temporada toda, o time de maior
   Elo vence só 55% dos jogos: no profissional, o resultado se decide dentro do jogo.
