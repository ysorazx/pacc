ARG ?= config.json

install:
	uv sync

run:
	uv run python pac-man.py $(ARG)

debug:
	uv run python -m pdb pac-man.py $(ARG)

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache

lint:
	uv run flake8 .
	uv run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	uv run flake8 .
	uv run mypy . --strict

test:
	uv run python -m pytest

.PHONY: install run debug clean lint lint-strict test
