# Data Warehouse - NBA

## Visão Geral

Este documento define a estrutura do Data Warehouse para dados da NBA, utilizando o modelo dimensional **Star Schema**, otimizado para implementação no Google BigQuery. O Data Warehouse foi projetado para suportar análises históricas, estatísticas de performance e estudos de tendências da NBA desde 1946 até 2023.

### Características Principais

- **Modelo**: Star Schema (Modelo Estrela)
- **Granularidade**: Por jogo (cada linha representa um jogo completo)
- **Período de Dados**: 1946-11-01 a 2023-06-12
- **Volume Estimado**: ~65.698 registros na tabela fato principal
- **Plataforma Alvo**: Google BigQuery

### Objetivos do Data Warehouse

- Facilitar análises históricas e estatísticas da NBA
- Suportar consultas analíticas complexas com alta performance
- Permitir análises de performance de jogadores e times
- Habilitar estudos de tendências temporais
- Suportar visualizações e dashboards analíticos

## Modelo Conceitual

### Arquitetura Star Schema

O modelo Star Schema consiste em uma **tabela fato central** (`fato_jogos`) rodeada por **tabelas dimensão** que fornecem contexto descritivo para as métricas armazenadas na tabela fato.

```
                    ┌─────────────┐
                    │ dim_tempo   │
                    └──────┬──────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
┌───────▼──────┐   ┌───────▼──────┐   ┌───────▼──────┐
│  dim_time    │   │ fato_jogos   │   │ dim_temporada│
│  (mandante)  │───┤              ├───┤             │
└──────────────┘   │              │   └─────────────┘
                   │              │
┌──────────────┐   │              │   ┌─────────────┐
│  dim_time    │───┤              ├───┤ dim_tipo_   │
│  (visitante) │   │              │   │    jogo     │
└──────────────┘   └──────────────┘   └─────────────┘
```

### Relacionamentos

- **fato_jogos** → **dim_tempo**: Um jogo ocorre em uma data específica
- **fato_jogos** → **dim_time** (mandante): Um jogo tem um time mandante
- **fato_jogos** → **dim_time** (visitante): Um jogo tem um time visitante
- **fato_jogos** → **dim_temporada**: Um jogo pertence a uma temporada
- **fato_jogos** → **dim_tipo_jogo**: Um jogo tem um tipo (Regular Season/Playoffs)

## Estrutura das Tabelas

### Tabela Fato Principal

#### `fato_jogos`

Tabela central do modelo Star Schema contendo todas as métricas e estatísticas agregadas por jogo.

**Granularidade**: Uma linha por jogo

**Chaves Estrangeiras**:
- `data_id` → `dim_tempo.data_id`
- `time_mandante_id` → `dim_time.time_id`
- `time_visitante_id` → `dim_time.time_id`
- `temporada_id` → `dim_temporada.temporada_id`
- `tipo_jogo_id` → `dim_tipo_jogo.tipo_jogo_id`

**Colunas**:

| Coluna | Tipo BigQuery | Descrição |
|--------|---------------|-----------|
| `jogo_id` | INT64 | Identificador único do jogo (chave primária) |
| `data_id` | INT64 | Chave estrangeira para dim_tempo (formato YYYYMMDD) |
| `data_completa` | DATE | Data completa do jogo (para particionamento) |
| `time_mandante_id` | INT64 | Chave estrangeira para dim_time (time mandante) |
| `time_visitante_id` | INT64 | Chave estrangeira para dim_time (time visitante) |
| `temporada_id` | INT64 | Chave estrangeira para dim_temporada |
| `tipo_jogo_id` | INT64 | Chave estrangeira para dim_tipo_jogo |
| `publico` | INT64 | Público presente no jogo (pode ser NULL) |
| **Estatísticas Mandante** | | |
| `pts_mandante` | INT64 | Pontos do time mandante |
| `fg_mandante` | INT64 | Arremessos convertidos (field goals) |
| `fga_mandante` | INT64 | Arremessos tentados (field goals attempted) |
| `fg3_mandante` | INT64 | Arremessos de 3 pontos convertidos |
| `fg3a_mandante` | INT64 | Arremessos de 3 pontos tentados |
| `ft_mandante` | INT64 | Lances livres convertidos |
| `fta_mandante` | INT64 | Lances livres tentados |
| `orb_mandante` | INT64 | Rebotes ofensivos |
| `drb_mandante` | INT64 | Rebotes defensivos |
| `ast_mandante` | INT64 | Assistências |
| `stl_mandante` | INT64 | Roubos de bola |
| `blk_mandante` | INT64 | Bloqueios |
| `tov_mandante` | INT64 | Turnovers |
| `pf_mandante` | INT64 | Faltas pessoais |
| `plus_minus_mandante` | INT64 | Plus/minus do time mandante |
| **Estatísticas Visitante** | | |
| `pts_visitante` | INT64 | Pontos do time visitante |
| `fg_visitante` | INT64 | Arremessos convertidos |
| `fga_visitante` | INT64 | Arremessos tentados |
| `fg3_visitante` | INT64 | Arremessos de 3 pontos convertidos |
| `fg3a_visitante` | INT64 | Arremessos de 3 pontos tentados |
| `ft_visitante` | INT64 | Lances livres convertidos |
| `fta_visitante` | INT64 | Lances livres tentados |
| `orb_visitante` | INT64 | Rebotes ofensivos |
| `drb_visitante` | INT64 | Rebotes defensivos |
| `ast_visitante` | INT64 | Assistências |
| `stl_visitante` | INT64 | Roubos de bola |
| `blk_visitante` | INT64 | Bloqueios |
| `tov_visitante` | INT64 | Turnovers |
| `pf_visitante` | INT64 | Faltas pessoais |
| `plus_minus_visitante` | INT64 | Plus/minus do time visitante |
| **Estatísticas Avançadas Mandante** | | |
| `pts_paint_mandante` | INT64 | Pontos na pintura |
| `pts_2nd_chance_mandante` | INT64 | Pontos de segunda chance |
| `pts_fb_mandante` | INT64 | Pontos em fast break |
| `pts_off_tov_mandante` | INT64 | Pontos após turnovers |
| **Estatísticas Avançadas Visitante** | | |
| `pts_paint_visitante` | INT64 | Pontos na pintura |
| `pts_2nd_chance_visitante` | INT64 | Pontos de segunda chance |
| `pts_fb_visitante` | INT64 | Pontos em fast break |
| `pts_off_tov_visitante` | INT64 | Pontos após turnovers |

**Otimizações BigQuery**:
- **Particionamento**: Por `data_completa` (partição mensal usando `DATE_TRUNC(data_completa, MONTH)`)
- **Clustering**: Por `temporada_id`, `time_mandante_id`, `time_visitante_id`

**Observações sobre Valores NULL**:
- `publico` pode ser NULL quando a informação não está disponível
- Estatísticas avançadas podem ser NULL para jogos antigos onde não eram coletadas
- Percentuais podem ser calculados quando necessário: `fg_pct = fg / fga`, `fg3_pct = fg3 / fg3a`, `ft_pct = ft / fta`
- Rebotes totais podem ser calculados: `trb = orb + drb`

### Tabelas Dimensão

#### `dim_tempo`

Dimensão temporal com atributos hierárquicos para análises por período.

**Chave Primária**: `data_id` (INT64) - Formato YYYYMMDD

**Colunas**:

| Coluna | Tipo BigQuery | Descrição |
|--------|---------------|-----------|
| `data_id` | INT64 | Chave primária (YYYYMMDD) |
| `data_completa` | DATE | Data completa |
| `ano` | INT64 | Ano (1946-2023) |
| `mes` | INT64 | Mês (1-12) |
| `dia` | INT64 | Dia do mês (1-31) |
| `trimestre` | INT64 | Trimestre (1-4) |
| `dia_semana` | INT64 | Dia da semana (1=Segunda, 7=Domingo) |
| `nome_dia_semana` | STRING | Nome do dia da semana |
| `nome_mes` | STRING | Nome do mês |
| `trimestre_nome` | STRING | Nome do trimestre (Q1, Q2, Q3, Q4) |
| `eh_fim_semana` | BOOL | Indica se é fim de semana |
| `temporada_nba` | STRING | Temporada da NBA (ex: "2022-23") |
| `mes_temporada` | INT64 | Mês dentro da temporada NBA |

**Observações**:
- Tabela pré-populada com todas as datas do período (1946-2023)
- Permite análises por múltiplas granularidades temporais
- Suporta hierarquias: Ano → Trimestre → Mês → Dia

#### `dim_time`

Dimensão de times/franquias da NBA.

**Chave Primária**: `time_id` (INT64)

**Colunas**:

| Coluna | Tipo BigQuery | Descrição |
|--------|---------------|-----------|
| `time_id` | INT64 | Chave primária |
| `nome_completo` | STRING | Nome completo do time |
| `abreviacao` | STRING | Abreviação (ex: "LAL", "BOS") |
| `apelido` | STRING | Apelido do time |
| `cidade` | STRING | Cidade sede |
| `estado` | STRING | Estado (abreviação) |

**Observações**:
- Inclui times históricos que mudaram de cidade/nome
- Para análises históricas precisas, considerar implementar SCD Type 2 (Slowly Changing Dimension) se necessário

#### `dim_jogador`

Dimensão de jogadores da NBA.

**Chave Primária**: `jogador_id` (INT64)

**Colunas**:

| Coluna | Tipo BigQuery | Descrição |
|--------|---------------|-----------|
| `jogador_id` | INT64 | Chave primária |
| `nome_completo` | STRING | Nome completo |
| `data_nascimento` | DATE | Data de nascimento |
| `altura` | FLOAT64 | Altura em metros (convertido de formato pés-polegadas) |
| `peso` | FLOAT64 | Peso em quilogramas |
| `posicao` | STRING | Posição principal (PG, SG, SF, PF, C) |
| `pais_origem` | STRING | País de origem |
| `universidade` | STRING | Universidade (se aplicável) |
| `ano_draft` | INT64 | Ano do draft |
| `pick_draft` | INT64 | Pick geral do draft |
| `time_draft_id` | INT64 | Time que selecionou no draft |
| `time_atual_id` | INT64 | Time atual (pode ser NULL) |
| `is_active` | BOOL | Indica se está ativo |

**Observações**:
- Informações de draft podem ser NULL para jogadores não draftados
- Atributos como `time_atual_id` podem mudar ao longo do tempo
- A idade pode ser calculada dinamicamente a partir de `data_nascimento`
- **Nota**: Esta dimensão não é diretamente usada na `fato_jogos` (granularidade por jogo), mas está disponível para futuros data marts de performance de jogadores

#### `dim_temporada`

Dimensão de temporadas da NBA.

**Chave Primária**: `temporada_id` (INT64)

**Colunas**:

| Coluna | Tipo BigQuery | Descrição |
|--------|---------------|-----------|
| `temporada_id` | INT64 | Chave primária |
| `ano_temporada` | INT64 | Ano da temporada (ano de início) |
| `temporada_nome` | STRING | Nome da temporada (ex: "2022-23") |
| `data_inicio` | DATE | Data de início da temporada |
| `data_fim` | DATE | Data de fim da temporada |
| `data_inicio_playoffs` | DATE | Data de início dos playoffs (calculado a partir dos jogos) |
| `data_fim_playoffs` | DATE | Data de fim dos playoffs (calculado a partir dos jogos) |
| `numero_jogos_regulares` | INT64 | Número de jogos da temporada regular (calculado) |
| `numero_jogos_playoffs` | INT64 | Número de jogos dos playoffs (calculado) |

**Observações**:
- Uma linha por temporada (1946-47 até 2022-23)
- Datas e contagens de jogos são calculadas a partir dos dados de `game.csv`
- Campos de playoffs podem ser NULL se a temporada não teve playoffs

#### `dim_tipo_jogo`

Dimensão de tipos de jogo.

**Chave Primária**: `tipo_jogo_id` (INT64)

**Colunas**:

| Coluna | Tipo BigQuery | Descrição |
|--------|---------------|-----------|
| `tipo_jogo_id` | INT64 | Chave primária |
| `tipo` | STRING | Tipo principal (Regular Season, Playoffs, All-Star, Pre-Season) |
| `ordem` | INT64 | Ordem para ordenação (1=Regular Season, 2=Playoffs, 3=All-Star, 4=Pre-Season) |

**Valores Esperados**:
- Regular Season
- Playoffs
- All-Star
- Pre-Season