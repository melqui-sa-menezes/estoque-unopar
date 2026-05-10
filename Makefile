.PHONY: help install sync lock run test test-unit test-integration test-cov \
        lint format check migrate makemigrations shell superuser loaddata seed clean

PYTHON := uv run python
MANAGE := $(PYTHON) manage.py
PYTHONPATH := src

help:
	@echo "Targets disponiveis:"
	@echo "  install         Instala uv e dependencias"
	@echo "  sync            Sincroniza ambiente com uv.lock"
	@echo "  lock            Atualiza uv.lock"
	@echo "  run             Inicia servidor de desenvolvimento"
	@echo "  migrate         Aplica migrations"
	@echo "  makemigrations  Cria novas migrations"
	@echo "  loaddata        Carrega fixtures de dados de exemplo"
	@echo "  seed            Aplica migrations e carrega fixtures"
	@echo "  superuser       Cria superusuario Django"
	@echo "  shell           Django shell"
	@echo "  test            Roda todos os testes"
	@echo "  test-unit       Roda apenas testes unitarios"
	@echo "  test-integration Roda testes de integracao"
	@echo "  test-cov        Roda testes com cobertura"
	@echo "  lint            Lint com ruff"
	@echo "  format          Formata codigo"
	@echo "  check           Lint + format-check + mypy"
	@echo "  clean           Remove caches"

install:
	@command -v uv >/dev/null 2>&1 || curl -LsSf https://astral.sh/uv/install.sh | sh
	uv sync --all-groups

sync:
	uv sync --all-groups

lock:
	uv lock

run:
	PYTHONPATH=$(PYTHONPATH) $(MANAGE) runserver 0.0.0.0:8000

migrate:
	PYTHONPATH=$(PYTHONPATH) $(MANAGE) migrate

makemigrations:
	PYTHONPATH=$(PYTHONPATH) $(MANAGE) makemigrations

superuser:
	PYTHONPATH=$(PYTHONPATH) $(MANAGE) createsuperuser

loaddata:
	PYTHONPATH=$(PYTHONPATH) $(MANAGE) loaddata locations categories products movements

seed: migrate loaddata
	@echo "Database seeded with sample data"

shell:
	PYTHONPATH=$(PYTHONPATH) $(MANAGE) shell

test:
	PYTHONPATH=$(PYTHONPATH) uv run pytest

test-unit:
	PYTHONPATH=$(PYTHONPATH) uv run pytest tests/unit -v

test-integration:
	PYTHONPATH=$(PYTHONPATH) uv run pytest tests/integration -v

test-cov:
	PYTHONPATH=$(PYTHONPATH) uv run pytest --cov=src --cov-report=html --cov-report=term-missing

lint:
	PYTHONPATH=$(PYTHONPATH) uv run ruff check src tests

format:
	PYTHONPATH=$(PYTHONPATH) uv run ruff format src tests
	PYTHONPATH=$(PYTHONPATH) uv run ruff check --fix src tests

check: lint
	PYTHONPATH=$(PYTHONPATH) uv run ruff format --check src tests
	PYTHONPATH=$(PYTHONPATH) uv run mypy src

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +
	find . -type d -name .ruff_cache -exec rm -rf {} +
	find . -type d -name .mypy_cache -exec rm -rf {} +
	find . -type d -name htmlcov -exec rm -rf {} +
	rm -rf .coverage coverage.xml dist build *.egg-info
