.PHONY: run test test-fast lint types

run:
	uv run uvicorn cart.main:app --app-dir src --reload

test:
	uv run pytest -q

test-fast:
	uv run pytest -q -x --no-header

lint:
	uv run ruff check .

types:
	uv run mypy .
