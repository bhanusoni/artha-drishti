.PHONY: setup ensure-uv run test clean help

help:
	@echo "ArthaDrishti — available targets:"
	@echo "  make setup   Create venv, install dependencies, copy .env.example"
	@echo "  make run     Run the ArthaDrishti pipeline"
	@echo "  make test    Run the test suite with pytest"
	@echo "  make clean   Remove caches, venv, and build artefacts"

ensure-uv:
	@command -v uv >/dev/null 2>&1 || \
		(echo "uv not found — installing..." && \
		curl -LsSf https://astral.sh/uv/install.sh | sh && \
		echo "uv installed. You may need to restart your shell or run: source ~/.local/bin/env")

setup: ensure-uv
	uv venv
	uv pip install -r requirements.txt
	@if [ ! -f .env ]; then cp .env.example .env && echo ".env created from .env.example"; fi
	@mkdir -p data/reports
	@echo "Setup complete. Edit .env and config/portfolio.csv before running."

run:
	PYTHONPATH=. uv run python artha_drishti/main.py

test:
	PYTHONPATH=. uv run pytest tests/ -v

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	rm -rf .venv venv build dist *.egg-info
	@echo "Clean complete."
