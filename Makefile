.PHONY: install dev test lint typecheck format doctor clean

PYTHON := python3
UV := uv

# Install production deps
install:
	$(UV) sync

# Install all dev deps
dev:
	$(UV) sync --extra dev

# Run tests (excluding slow/integration by default)
test:
	$(UV) run pytest tests/ -m "not slow and not integration"

# Run all tests including slow
test-all:
	$(UV) run pytest tests/

# Ruff lint check
lint:
	$(UV) run ruff check src/ tests/

# Mypy type check
typecheck:
	$(UV) run mypy src/safarigemma/

# Ruff format
format:
	$(UV) run ruff format src/ tests/
	$(UV) run ruff check --fix src/ tests/

# Environment health check
doctor:
	$(UV) run safari doctor

# Remove build artifacts and caches
clean:
	rm -rf dist/ build/ .eggs/
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true

# Validate manifests (languages.yaml, models.yaml)
validate:
	$(UV) run python scripts/validate_manifests.py
