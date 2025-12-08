.PHONY: help criar-dw rodar-etl

help:
	@echo "Makefile para gerenciar o Data Warehouse da NBA"
	@echo ""
	@echo "Comandos disponíveis:"
	@echo "  make criar-dw    - Cria os schemas das tabelas no BigQuery"
	@echo "  make rodar-etl    - Executa o processo ETL completo"
	@echo "  make help         - Mostra esta mensagem de ajuda"

criar-dw:
	@echo "=========================================="
	@echo "Criando schemas do Data Warehouse..."
	@echo "=========================================="
	uv run python criar_schemas_dw.py

rodar-etl:
	@echo "=========================================="
	@echo "Executando processo ETL..."
	@echo "=========================================="
	uv run python -m etl.main

