#!/usr/bin/env python3
"""
Script para criar os schemas das tabelas do Data Warehouse da NBA no BigQuery.

Este script cria apenas as definições (schemas) das tabelas, sem popular dados.
A população dos dados será feita posteriormente via ETL.

Uso:
    python criar_schemas_dw.py
"""

from google.cloud import bigquery
from google.cloud.exceptions import NotFound, Conflict
import sys

# ============================================================================
# CONFIGURAÇÃO
# ============================================================================

PROJECT_ID = "projeto-nba-480516"  # ALTERE: ID do seu projeto GCP
DATASET_ID = "nba_dw"  # Nome do dataset do Data Warehouse
LOCATION = "US"  # Localização do dataset (US, EU, southamerica-east1, etc.)

# ============================================================================
# FUNÇÕES AUXILIARES
# ============================================================================

def criar_dataset(client, dataset_id, description):
    """Cria um dataset no BigQuery se não existir"""
    dataset_ref = client.dataset(dataset_id)
    
    try:
        client.get_dataset(dataset_ref)
        print(f"✓ Dataset '{dataset_id}' já existe")
        return True
    except NotFound:
        try:
            dataset = bigquery.Dataset(dataset_ref)
            dataset.description = description
            dataset.location = LOCATION
            dataset = client.create_dataset(dataset)
            print(f"✓ Dataset '{dataset_id}' criado com sucesso")
            return True
        except Exception as e:
            print(f"✗ Erro ao criar dataset '{dataset_id}': {e}")
            return False


def criar_tabela(client, table_id, schema, description, partition_field=None, cluster_fields=None):
    """Cria uma tabela no BigQuery com schema, particionamento e clustering opcionais"""
    try:
        # Verificar se tabela já existe
        try:
            client.get_table(table_id)
            print(f"  ⚠ Tabela '{table_id.split('.')[-1]}' já existe, pulando...")
            return True
        except NotFound:
            pass
        
        # Criar tabela
        table = bigquery.Table(table_id, schema=schema)
        table.description = description
        
        # Configurar particionamento se especificado
        if partition_field:
            table.time_partitioning = bigquery.TimePartitioning(
                type_=bigquery.TimePartitioningType.MONTH,
                field=partition_field
            )
        
        # Configurar clustering se especificado
        if cluster_fields:
            table.clustering_fields = cluster_fields
        
        table = client.create_table(table)
        print(f"  ✓ Tabela '{table_id.split('.')[-1]}' criada com sucesso")
        return True
        
    except Conflict:
        print(f"  ⚠ Tabela '{table_id.split('.')[-1]}' já existe")
        return True
    except Exception as e:
        print(f"  ✗ Erro ao criar tabela '{table_id.split('.')[-1]}': {e}")
        return False


# ============================================================================
# FUNÇÕES DE CRIAÇÃO DE TABELAS
# ============================================================================

def criar_dim_tipo_jogo(client, project_id, dataset_id):
    """Cria a dimensão dim_tipo_jogo"""
    table_id = f"{project_id}.{dataset_id}.dim_tipo_jogo"
    
    schema = [
        bigquery.SchemaField("tipo_jogo_id", "INTEGER", mode="REQUIRED", description="Chave primária"),
        bigquery.SchemaField("tipo", "STRING", mode="REQUIRED", description="Tipo principal (Regular Season, Playoffs)"),
        bigquery.SchemaField("ordem", "INTEGER", description="Ordem para ordenação (1=Regular Season, 2-6=Playoffs)"),
    ]
    
    description = "Dimensão de tipos de jogo (Regular Season, Playoffs)"
    return criar_tabela(client, table_id, schema, description)


def criar_dim_tempo(client, project_id, dataset_id):
    """Cria a dimensão dim_tempo"""
    table_id = f"{project_id}.{dataset_id}.dim_tempo"
    
    schema = [
        bigquery.SchemaField("data_id", "INTEGER", mode="REQUIRED", description="Chave primária (YYYYMMDD)"),
        bigquery.SchemaField("data_completa", "DATE", mode="REQUIRED", description="Data completa"),
        bigquery.SchemaField("ano", "INTEGER", mode="REQUIRED", description="Ano (1946-2023)"),
        bigquery.SchemaField("mes", "INTEGER", mode="REQUIRED", description="Mês (1-12)"),
        bigquery.SchemaField("dia", "INTEGER", mode="REQUIRED", description="Dia do mês (1-31)"),
        bigquery.SchemaField("trimestre", "INTEGER", mode="REQUIRED", description="Trimestre (1-4)"),
        bigquery.SchemaField("dia_semana", "INTEGER", description="Dia da semana (1=Segunda, 7=Domingo)"),
        bigquery.SchemaField("nome_dia_semana", "STRING", description="Nome do dia da semana"),
        bigquery.SchemaField("nome_mes", "STRING", description="Nome do mês"),
        bigquery.SchemaField("trimestre_nome", "STRING", description="Nome do trimestre (Q1, Q2, Q3, Q4)"),
        bigquery.SchemaField("eh_fim_semana", "BOOLEAN", description="Indica se é fim de semana"),
        bigquery.SchemaField("temporada_nba", "STRING", description="Temporada da NBA (ex: '2022-23')"),
        bigquery.SchemaField("mes_temporada", "INTEGER", description="Mês dentro da temporada NBA"),
    ]
    
    description = "Dimensão temporal com atributos hierárquicos para análises por período"
    return criar_tabela(client, table_id, schema, description)


def criar_dim_time(client, project_id, dataset_id):
    """Cria a dimensão dim_time"""
    table_id = f"{project_id}.{dataset_id}.dim_time"
    
    schema = [
        bigquery.SchemaField("time_id", "INTEGER", mode="REQUIRED", description="Chave primária"),
        bigquery.SchemaField("nome_completo", "STRING", mode="REQUIRED", description="Nome completo do time"),
        bigquery.SchemaField("abreviacao", "STRING", description="Abreviação (ex: 'LAL', 'BOS')"),
        bigquery.SchemaField("apelido", "STRING", description="Apelido do time"),
        bigquery.SchemaField("cidade", "STRING", description="Cidade sede"),
        bigquery.SchemaField("estado", "STRING", description="Estado (abreviação)"),
    ]
    
    description = "Dimensão de times/franquias da NBA"
    return criar_tabela(client, table_id, schema, description)


def criar_dim_temporada(client, project_id, dataset_id):
    """Cria a dimensão dim_temporada"""
    table_id = f"{project_id}.{dataset_id}.dim_temporada"
    
    schema = [
        bigquery.SchemaField("temporada_id", "INTEGER", mode="REQUIRED", description="Chave primária"),
        bigquery.SchemaField("ano_temporada", "INTEGER", mode="REQUIRED", description="Ano da temporada (ano de início)"),
        bigquery.SchemaField("temporada_nome", "STRING", mode="REQUIRED", description="Nome da temporada (ex: '2022-23')"),
        bigquery.SchemaField("data_inicio", "DATE", description="Data de início da temporada"),
        bigquery.SchemaField("data_fim", "DATE", description="Data de fim da temporada"),
        bigquery.SchemaField("data_inicio_playoffs", "DATE", description="Data de início dos playoffs"),
        bigquery.SchemaField("data_fim_playoffs", "DATE", description="Data de fim dos playoffs"),
        bigquery.SchemaField("numero_jogos_regulares", "INTEGER", description="Número de jogos da temporada regular"),
        bigquery.SchemaField("numero_jogos_playoffs", "INTEGER", description="Número de jogos dos playoffs"),
    ]
    
    description = "Dimensão de temporadas da NBA"
    return criar_tabela(client, table_id, schema, description)


def criar_dim_jogador(client, project_id, dataset_id):
    """Cria a dimensão dim_jogador"""
    table_id = f"{project_id}.{dataset_id}.dim_jogador"
    
    schema = [
        bigquery.SchemaField("jogador_id", "INTEGER", mode="REQUIRED", description="Chave primária"),
        bigquery.SchemaField("nome_completo", "STRING", mode="REQUIRED", description="Nome completo"),
        bigquery.SchemaField("data_nascimento", "DATE", description="Data de nascimento"),
        bigquery.SchemaField("altura", "FLOAT", description="Altura em metros"),
        bigquery.SchemaField("peso", "FLOAT", description="Peso em quilogramas"),
        bigquery.SchemaField("posicao", "STRING", description="Posição principal (PG, SG, SF, PF, C)"),
        bigquery.SchemaField("pais_origem", "STRING", description="País de origem"),
        bigquery.SchemaField("universidade", "STRING", description="Universidade (se aplicável)"),
        bigquery.SchemaField("ano_draft", "INTEGER", description="Ano do draft"),
        bigquery.SchemaField("pick_draft", "INTEGER", description="Pick geral do draft"),
        bigquery.SchemaField("time_draft_id", "INTEGER", description="Time que selecionou no draft"),
        bigquery.SchemaField("time_atual_id", "INTEGER", description="Time atual (pode ser NULL)"),
        bigquery.SchemaField("is_active", "BOOLEAN", description="Indica se está ativo"),
    ]
    
    description = "Dimensão de jogadores da NBA"
    return criar_tabela(client, table_id, schema, description)


def criar_fato_jogos(client, project_id, dataset_id):
    """Cria a tabela fato fato_jogos com particionamento e clustering"""
    table_id = f"{project_id}.{dataset_id}.fato_jogos"
    
    schema = [
        # Chaves e identificadores
        bigquery.SchemaField("jogo_id", "INTEGER", mode="REQUIRED", description="Identificador único do jogo (chave primária)"),
        bigquery.SchemaField("data_id", "INTEGER", mode="REQUIRED", description="Chave estrangeira para dim_tempo (formato YYYYMMDD)"),
        bigquery.SchemaField("data_completa", "DATE", mode="REQUIRED", description="Data completa do jogo (para particionamento)"),
        bigquery.SchemaField("time_mandante_id", "INTEGER", mode="REQUIRED", description="Chave estrangeira para dim_time (time mandante)"),
        bigquery.SchemaField("time_visitante_id", "INTEGER", mode="REQUIRED", description="Chave estrangeira para dim_time (time visitante)"),
        bigquery.SchemaField("temporada_id", "INTEGER", mode="REQUIRED", description="Chave estrangeira para dim_temporada"),
        bigquery.SchemaField("tipo_jogo_id", "INTEGER", mode="REQUIRED", description="Chave estrangeira para dim_tipo_jogo"),
        bigquery.SchemaField("publico", "INTEGER", description="Público presente no jogo (pode ser NULL)"),
        
        # Estatísticas Mandante
        bigquery.SchemaField("pts_mandante", "INTEGER", description="Pontos do time mandante"),
        bigquery.SchemaField("fg_mandante", "INTEGER", description="Arremessos convertidos (field goals)"),
        bigquery.SchemaField("fga_mandante", "INTEGER", description="Arremessos tentados (field goals attempted)"),
        bigquery.SchemaField("fg3_mandante", "INTEGER", description="Arremessos de 3 pontos convertidos"),
        bigquery.SchemaField("fg3a_mandante", "INTEGER", description="Arremessos de 3 pontos tentados"),
        bigquery.SchemaField("ft_mandante", "INTEGER", description="Lances livres convertidos"),
        bigquery.SchemaField("fta_mandante", "INTEGER", description="Lances livres tentados"),
        bigquery.SchemaField("orb_mandante", "INTEGER", description="Rebotes ofensivos"),
        bigquery.SchemaField("drb_mandante", "INTEGER", description="Rebotes defensivos"),
        bigquery.SchemaField("ast_mandante", "INTEGER", description="Assistências"),
        bigquery.SchemaField("stl_mandante", "INTEGER", description="Roubos de bola"),
        bigquery.SchemaField("blk_mandante", "INTEGER", description="Bloqueios"),
        bigquery.SchemaField("tov_mandante", "INTEGER", description="Turnovers"),
        bigquery.SchemaField("pf_mandante", "INTEGER", description="Faltas pessoais"),
        bigquery.SchemaField("plus_minus_mandante", "INTEGER", description="Plus/minus do time mandante"),
        
        # Estatísticas Visitante
        bigquery.SchemaField("pts_visitante", "INTEGER", description="Pontos do time visitante"),
        bigquery.SchemaField("fg_visitante", "INTEGER", description="Arremessos convertidos"),
        bigquery.SchemaField("fga_visitante", "INTEGER", description="Arremessos tentados"),
        bigquery.SchemaField("fg3_visitante", "INTEGER", description="Arremessos de 3 pontos convertidos"),
        bigquery.SchemaField("fg3a_visitante", "INTEGER", description="Arremessos de 3 pontos tentados"),
        bigquery.SchemaField("ft_visitante", "INTEGER", description="Lances livres convertidos"),
        bigquery.SchemaField("fta_visitante", "INTEGER", description="Lances livres tentados"),
        bigquery.SchemaField("orb_visitante", "INTEGER", description="Rebotes ofensivos"),
        bigquery.SchemaField("drb_visitante", "INTEGER", description="Rebotes defensivos"),
        bigquery.SchemaField("ast_visitante", "INTEGER", description="Assistências"),
        bigquery.SchemaField("stl_visitante", "INTEGER", description="Roubos de bola"),
        bigquery.SchemaField("blk_visitante", "INTEGER", description="Bloqueios"),
        bigquery.SchemaField("tov_visitante", "INTEGER", description="Turnovers"),
        bigquery.SchemaField("pf_visitante", "INTEGER", description="Faltas pessoais"),
        bigquery.SchemaField("plus_minus_visitante", "INTEGER", description="Plus/minus do time visitante"),
        
        # Estatísticas Avançadas Mandante
        bigquery.SchemaField("pts_paint_mandante", "INTEGER", description="Pontos na pintura"),
        bigquery.SchemaField("pts_2nd_chance_mandante", "INTEGER", description="Pontos de segunda chance"),
        bigquery.SchemaField("pts_fb_mandante", "INTEGER", description="Pontos em fast break"),
        bigquery.SchemaField("pts_off_tov_mandante", "INTEGER", description="Pontos após turnovers"),
        
        # Estatísticas Avançadas Visitante
        bigquery.SchemaField("pts_paint_visitante", "INTEGER", description="Pontos na pintura"),
        bigquery.SchemaField("pts_2nd_chance_visitante", "INTEGER", description="Pontos de segunda chance"),
        bigquery.SchemaField("pts_fb_visitante", "INTEGER", description="Pontos em fast break"),
        bigquery.SchemaField("pts_off_tov_visitante", "INTEGER", description="Pontos após turnovers"),
    ]
    
    description = "Tabela central do modelo Star Schema contendo todas as métricas e estatísticas agregadas por jogo"
    
    # Particionamento mensal e clustering
    partition_field = "data_completa"
    cluster_fields = ["temporada_id", "time_mandante_id", "time_visitante_id"]
    
    return criar_tabela(
        client, 
        table_id, 
        schema, 
        description,
        partition_field=partition_field,
        cluster_fields=cluster_fields
    )


# ============================================================================
# FUNÇÃO PRINCIPAL
# ============================================================================

def main():
    """Função principal que orquestra a criação de todas as tabelas"""
    print("=" * 70)
    print("Criando Schemas do Data Warehouse da NBA no BigQuery")
    print("=" * 70)
    print(f"\nProjeto: {PROJECT_ID}")
    print(f"Dataset: {DATASET_ID}")
    print(f"Localização: {LOCATION}\n")
    
    # Verificar se PROJECT_ID foi alterado
    if PROJECT_ID == "seu-projeto-gcp":
        print("✗ ERRO: Por favor, altere a variável PROJECT_ID no script!")
        print("   Edite a linha: PROJECT_ID = 'seu-projeto-gcp'")
        sys.exit(1)
    
    # Inicializar cliente BigQuery
    try:
        client = bigquery.Client(project=PROJECT_ID)
        print("✓ Cliente BigQuery inicializado\n")
    except Exception as e:
        print(f"✗ Erro ao inicializar cliente BigQuery: {e}")
        sys.exit(1)
    
    # Criar dataset
    print("[1/3] Criando dataset...")
    if not criar_dataset(client, DATASET_ID, "Data Warehouse da NBA"):
        print("\n✗ Falha ao criar dataset. Abortando.")
        sys.exit(1)
    print()
    
    # Criar dimensões
    print("[2/3] Criando dimensões...")
    resultados = []
    
    print("\n  Criando dim_tipo_jogo...")
    resultados.append(("dim_tipo_jogo", criar_dim_tipo_jogo(client, PROJECT_ID, DATASET_ID)))
    
    print("\n  Criando dim_tempo...")
    resultados.append(("dim_tempo", criar_dim_tempo(client, PROJECT_ID, DATASET_ID)))
    
    print("\n  Criando dim_temporada...")
    resultados.append(("dim_temporada", criar_dim_temporada(client, PROJECT_ID, DATASET_ID)))
    
    print("\n  Criando dim_time...")
    resultados.append(("dim_time", criar_dim_time(client, PROJECT_ID, DATASET_ID)))
    
    print("\n  Criando dim_jogador...")
    resultados.append(("dim_jogador", criar_dim_jogador(client, PROJECT_ID, DATASET_ID)))
    
    # Criar tabela fato
    print("\n[3/3] Criando tabela fato...")
    print("\n  Criando fato_jogos (com particionamento e clustering)...")
    resultados.append(("fato_jogos", criar_fato_jogos(client, PROJECT_ID, DATASET_ID)))
    
    # Resumo
    print("\n" + "=" * 70)
    print("RESUMO")
    print("=" * 70)
    
    sucesso = sum(1 for _, resultado in resultados if resultado)
    total = len(resultados)
    
    for nome, resultado in resultados:
        status = "✓" if resultado else "✗"
        print(f"{status} {nome}")
    
    print(f"\nTotal: {sucesso}/{total} tabelas criadas/verificadas com sucesso")
    
    if sucesso == total:
        print("\n✓ Todas as tabelas foram criadas ou já existem!")
        print(f"\nDataset: {PROJECT_ID}.{DATASET_ID}")
        print("Próximo passo: Implementar ETL para popular as tabelas")
    else:
        print("\n⚠ Algumas tabelas não foram criadas. Verifique os erros acima.")
        sys.exit(1)


if __name__ == "__main__":
    main()

