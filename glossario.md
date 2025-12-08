# Glossário - Data Warehouse NBA

Este documento explica os termos e siglas utilizados nas tabelas do Data Warehouse da NBA.

## Estatísticas Básicas de Arremesso

### PTS (Points)
**Pontos** - Total de pontos marcados pelo time ou jogador no jogo.

### FG (Field Goals)
**Arremessos de campo convertidos** - Número de arremessos de 2 pontos convertidos (dentro da linha de 3 pontos).

### FGA (Field Goals Attempted)
**Arremessos de campo tentados** - Número total de arremessos de 2 pontos tentados.

### FG3 (3-Point Field Goals)
**Arremessos de 3 pontos convertidos** - Número de arremessos de 3 pontos convertidos.

### FG3A (3-Point Field Goals Attempted)
**Arremessos de 3 pontos tentados** - Número total de arremessos de 3 pontos tentados.

### FT (Free Throws)
**Lances livres convertidos** - Número de lances livres convertidos.

### FTA (Free Throws Attempted)
**Lances livres tentados** - Número total de lances livres tentados.

## Estatísticas de Rebotes

**Rebote** - Quando um jogador pega a bola após um arremesso que não entrou (errou a cesta). A bola quica no aro ou na tabela e volta, e qualquer jogador que pegar a bola marca um rebote. É uma estatística fundamental porque controla a posse de bola: rebotes ofensivos geram novas chances de pontuar, enquanto rebotes defensivos encerram a posse do adversário.

### ORB (Offensive Rebounds)
**Rebotes ofensivos** - Rebotes conquistados quando o time está atacando, geralmente após um arremesso perdido. Dá uma nova chance de ataque ao time.

### DRB (Defensive Rebounds)
**Rebotes defensivos** - Rebotes conquistados quando o time está defendendo, após um arremesso perdido do adversário. Encerra a posse do adversário e pode iniciar um contra-ataque.

### TRB (Total Rebounds)
**Rebotes totais** - Soma de rebotes ofensivos e defensivos. Calculado como: `TRB = ORB + DRB`.

## Estatísticas de Controle e Defesa

### AST (Assists)
**Assistências** - Passes que resultam diretamente em uma cesta convertida.

### STL (Steals)
**Roubos de bola** - Interceptações ou recuperações de bola do adversário.

### BLK (Blocks)
**Bloqueios** - Bloqueios de arremessos do adversário.

### TOV (Turnovers)
**Turnovers** - Perdas de posse de bola (erros, passes interceptados, violações).

### PF (Personal Fouls)
**Faltas pessoais** - Número de faltas cometidas pelo time.

## Estatísticas Avançadas

### Plus/Minus (+/-)
**Plus/minus** - Diferença de pontos quando um jogador ou time está em quadra. Positivo indica que o time marcou mais pontos do que sofreu durante o período em quadra.

### PTS Paint
**Pontos na pintura** - Pontos marcados dentro da área restritiva (garrafão).

### PTS 2nd Chance
**Pontos de segunda chance** - Pontos marcados após um rebote ofensivo.

### PTS FB (Fast Break)
**Pontos em fast break** - Pontos marcados em contra-ataques rápidos.

### PTS Off TOV
**Pontos após turnovers** - Pontos marcados após recuperar a posse de bola através de um turnover do adversário.

## Posições dos Jogadores

### PG (Point Guard)
**Armador** - Jogador responsável por organizar o ataque e distribuir a bola.

### SG (Shooting Guard)
**Ala-armador** - Jogador focado em arremessos e criação de jogadas.

### SF (Small Forward)
**Ala** - Jogador versátil que atua entre o garrafão e a linha de 3 pontos.

### PF (Power Forward)
**Ala-pivô** - Jogador que atua próximo ao garrafão, geralmente mais forte e físico.

### C (Center)
**Pivô** - Jogador que atua principalmente no garrafão, geralmente o mais alto do time.

## Termos de Estrutura do Data Warehouse

### DIM (Dimension)
**Dimensão** - Tabela que armazena atributos descritivos (ex: `dim_tempo`, `dim_time`, `dim_jogador`).

### FATO (Fact)
**Fato** - Tabela central que armazena métricas e eventos mensuráveis (ex: `fato_jogos`).

### Mandante
**Time mandante** - Time que joga em casa, no seu próprio ginásio.

### Visitante
**Time visitante** - Time que joga fora de casa, no ginásio do adversário.

## Termos de Temporada

### Regular Season
**Temporada regular** - Fase principal da temporada, onde todos os times jogam entre si para se classificar aos playoffs.

### Playoffs
**Playoffs** - Fase eliminatória pós-temporada regular, onde os melhores times competem pelo título.

### Fase dos Playoffs
- **1st Round** - Primeira rodada dos playoffs
- **Conference Semifinals** - Semifinais de conferência
- **Conference Finals** - Finais de conferência
- **Finals** - Finais da NBA

## Termos de Draft

### Draft
**Draft** - Processo anual onde times selecionam jogadores universitários ou internacionais para ingressar na NBA.

### Pick
**Escolha no draft** - Posição de seleção de um jogador no draft. O "pick geral" indica a posição total (1º, 2º, 3º, etc.).

## Termos Geográficos e Organizacionais

### Conferência
**Conferência** - Divisão geográfica da NBA:
- **East** (Leste) - Conferência Leste
- **West** (Oeste) - Conferência Oeste

### Divisão
**Divisão** - Subdivisão dentro de cada conferência (ex: Atlantic, Central, Southeast, Northwest, Pacific, Southwest).

## Termos Temporais

### Temporada NBA
**Temporada** - Período de um ano que compreende a temporada regular e os playoffs. Geralmente de outubro a junho do ano seguinte. Formato: "2022-23" (ano de início - dois últimos dígitos do ano de término).

### Data ID
**ID de data** - Identificador numérico da data no formato YYYYMMDD (ex: 20231225 para 25 de dezembro de 2023).

## Observações

- **Percentuais**: Podem ser calculados quando necessário:
  - `FG% = FG / FGA`
  - `FG3% = FG3 / FG3A`
  - `FT% = FT / FTA`

- **Sufixos**: As estatísticas nas tabelas podem ter sufixos `_mandante` ou `_visitante` para indicar qual time está sendo medido.

- **Valores NULL**: Algumas estatísticas avançadas podem ser NULL para jogos antigos onde não eram coletadas.

