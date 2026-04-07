# Developer convenience targets. Works on macOS / Linux / WSL.
# Windows users without `make` should run the equivalent commands from
# README → Quickstart, or use `scripts/` directly.

PY ?= .venv/bin/python
PIP ?= .venv/bin/pip

.PHONY: help install venv lint format test validate run docker-build docker-run sync-upstream

help:
	@echo "Targets:"
	@echo "  venv          Create .venv (Python 3.12+)"
	@echo "  install       Install pinned dependencies into .venv"
	@echo "  lint          Run ruff (lint + format check)"
	@echo "  format        Auto-fix lint and format"
	@echo "  test          Run pytest smoke suite"
	@echo "  validate      Validate .env without making network calls"
	@echo "  run           Start the agent (uses .env)"
	@echo "  docker-build  Build the Docker image"
	@echo "  docker-run    Run the Docker image with .env"
	@echo "  sync-upstream Pull latest changes from sanketagarwal/hyperliquid-trading-agent"

venv:
	python3 -m venv .venv

install: venv
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	$(PIP) install ruff pytest pip-audit pre-commit
	$(PY) -m pre_commit install || true

lint:
	$(PY) -m ruff check .
	$(PY) -m ruff format --check .

format:
	$(PY) -m ruff check --fix .
	$(PY) -m ruff format .

test:
	$(PY) -m pytest -q

validate:
	$(PY) scripts/validate_env.py

run: validate
	$(PY) src/main.py

docker-build:
	docker build -t hyperliquid-trading-agent:local .

docker-run:
	docker run --rm --env-file .env -p 3000:3000 hyperliquid-trading-agent:local

sync-upstream:
	git fetch upstream
	git merge upstream/master
