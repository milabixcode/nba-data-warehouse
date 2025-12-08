# NBA

## Visão Geral da Base de Dados

Esta base de dados contém informações históricas e estatísticas completas da NBA (National Basketball Association), abrangendo desde a temporada de 1946-47 até 2023. A base está estruturada em formato SQLite (`nba.sqlite`) e também disponível em arquivos CSV organizados no diretório `/database/csv`.

### Escopo Temporal
- **Período**: 1946-11-01 a 2023-06-12
- **Total de jogos**: 65.698 partidas
- **Total de jogadores**: 4.815 atletas
- **Total de times**: 30 franquias

## Estrutura Principal

### Tabelas de Jogos

**`game`** - Estatísticas completas de cada partida
- Dados de times mandante e visitante
- Estatísticas ofensivas e defensivas (pontos, rebotes, assistências, roubos de bola, bloqueios, turnovers)
- Percentuais de arremesso (campo, 3 pontos, lances livres)
- Resultado (vitória/derrota) e plus/minus
- Tipo de temporada (Regular Season, Playoffs)

**`game_summary`** - Informações gerais dos jogos
- Status do jogo, sequência, código
- Times envolvidos, temporada
- Informações de transmissão

**`game_info`** - Informações adicionais
- Data, público presente, horário do jogo

**`play_by_play`** - Detalhamento play-by-play das partidas
- Eventos individuais de cada jogo (arquivo muito grande, >200MB)

**`line_score`** - Placar por período/quartos

**`other_stats`** - Estatísticas avançadas
- Pontos na pintura, segunda chance, fast break
- Maior vantagem, mudanças de liderança, empates
- Turnovers de equipe, rebotes de equipe
- Pontos após turnovers

### Tabelas de Jogadores

**`player`** - Informações básicas dos jogadores
- ID, nome completo, primeiro e último nome
- Status ativo/inativo

**`common_player_info`** - Informações detalhadas dos jogadores
- Dados pessoais (data de nascimento, altura, peso, posição)
- Informações de carreira (anos de experiência, temporadas jogadas)
- Informações de draft (ano, rodada, número)
- Afiliação atual (time, número da camisa)
- Informações educacionais (universidade, país de origem)
- Flag de "Greatest 75" (jogadores dos 75 maiores da história)

**`inactive_players`** - Registro de jogadores inativos por jogo

**`draft_history`** - Histórico completo do draft
- Informações de cada seleção (ano, rodada, pick geral)
- Time que selecionou, tipo de draft
- Organização de origem do jogador

**`draft_combine_stats`** - Estatísticas do NBA Combine
- Métricas físicas e de performance dos prospects no draft

### Tabelas de Times

**`team`** - Informações básicas das franquias
- ID, nome completo, abreviação, apelido
- Cidade, estado, ano de fundação

**`team_info_common`** - Estatísticas e informações das temporadas
- Recorde (vitórias, derrotas, percentual)
- Classificação na conferência e divisão
- Rankings e médias de pontos, rebotes, assistências
- Pontos permitidos (defesa)

**`team_details`** - Detalhes adicionais dos times

**`team_history`** - Histórico das franquias

### Tabelas Auxiliares

**`officials`** - Informações sobre os árbitros dos jogos

## Características Principais

### Cobertura Histórica Completa
A base de dados cobre toda a história moderna da NBA desde sua fundação em 1946, incluindo:
- Todas as temporadas regulares
- Playoffs e finais
- Mudanças de franquias e expansões da liga

### Estatísticas Detalhadas
Para cada jogo estão disponíveis:
- Estatísticas tradicionais (pontos, rebotes, assistências, etc.)
- Percentuais de arremesso detalhados
- Estatísticas avançadas (pintura, segunda chance, fast break)
- Métricas de controle do jogo (maior vantagem, mudanças de liderança)

### Informações de Jogadores
- Dados demográficos e físicos
- Histórico completo de carreira
- Informações de draft e desenvolvimento
- Status atual e histórico de times

### Informações de Times
- Dados organizacionais e geográficos
- Performance por temporada
- Rankings e classificações
- Histórico completo das franquias

## Formato dos Dados

- **Banco de dados principal**: SQLite (`nba.sqlite`)
- **Arquivos CSV**: Versões em CSV de todas as tabelas no diretório `/database/csv`
- **Total de linhas**: Mais de 14 milhões de linhas de dados combinadas

## Utilidade

Esta base de dados é ideal para:
- Análises estatísticas e históricas
- Estudos de performance de jogadores e times
- Análises de tendências ao longo do tempo
- Projetos de machine learning e predição
- Visualizações e dashboards
- Pesquisas acadêmicas sobre basquete profissional