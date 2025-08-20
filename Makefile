# Quantum Trading Bot - Makefile
# Professional development workflow automation

.PHONY: help install install-dev test test-coverage lint format type-check clean run setup

# Default target
help:
	@echo "🤖 Quantum Trading Bot - Development Commands"
	@echo "============================================="
	@echo ""
	@echo "📦 Setup & Installation:"
	@echo "  install      Install production dependencies"
	@echo "  install-dev  Install all dependencies including dev tools"
	@echo "  setup        Complete development environment setup"
	@echo ""
	@echo "🧪 Testing & Quality:"
	@echo "  test         Run all tests"
	@echo "  test-cov     Run tests with coverage report"
	@echo "  lint         Run linting (flake8)"
	@echo "  format       Format code (black + isort)"
	@echo "  type-check   Run type checking (mypy)"
	@echo "  quality      Run all quality checks (lint + type-check + format)"
	@echo ""
	@echo "🚀 Running:"
	@echo "  run          Start the trading bot"
	@echo "  run-dev      Start bot with development logging"
	@echo ""
	@echo "🧹 Maintenance:"
	@echo "  clean        Clean cache and temporary files"
	@echo "  clean-all    Clean everything including venv"
	@echo ""

# Installation
install:
	@echo "📦 Installing production dependencies..."
	pip install -r requirements.txt

install-dev:
	@echo "📦 Installing development dependencies..."
	pip install -e ".[dev,test]"
	pre-commit install

setup: install-dev
	@echo "🔧 Setting up development environment..."
	@echo "✅ Development environment ready!"

# Testing
test:
	@echo "🧪 Running tests..."
	pytest tests/ -v

test-cov:
	@echo "📊 Running tests with coverage..."
	pytest tests/ -v --cov=src --cov-report=html --cov-report=term

# Code Quality
lint:
	@echo "🔍 Running linting..."
	flake8 src/ tests/

format:
	@echo "🎨 Formatting code..."
	black src/ tests/
	isort src/ tests/

type-check:
	@echo "🔍 Running type checking..."
	mypy src/

quality: lint type-check format
	@echo "✅ All quality checks completed!"

# Running
run:
	@echo "🚀 Starting Quantum Trading Bot..."
	python -m src.main

run-dev:
	@echo "🚀 Starting bot in development mode..."
	PYTHONPATH=. python src/main.py --log-level DEBUG

# Bot Configuration
config-bot1:
	@echo "🤖 Switching to Bot 1 (Quantum2Trading_bot)..."
	python scripts/setup_bot_config.py 1

config-bot2:
	@echo "🤖 Switching to Bot 2 (Quantum2Trading2_bot)..."
	python scripts/setup_bot_config.py 2

config-bot3:
	@echo "🤖 Switching to Bot 3 (Quantum2Rise_bot)..."
	python scripts/setup_bot_config.py 3

# Maintenance
clean:
	@echo "🧹 Cleaning cache and temporary files..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.log" -delete
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf htmlcov/
	rm -rf .coverage

clean-all: clean
	@echo "🧹 Deep cleaning..."
	rm -rf venv/
	rm -rf *.egg-info/
	rm -rf build/
	rm -rf dist/

# Development helpers
deps-update:
	@echo "📦 Updating dependencies..."
	pip list --outdated --format=freeze | grep -v '^\-e' | cut -d = -f 1 | xargs -n1 pip install -U

deps-check:
	@echo "🔍 Checking for security vulnerabilities..."
	pip-audit

# Docker (if needed)
docker-build:
	@echo "🐳 Building Docker image..."
	docker build -t quantum-trading-bot .

docker-run:
	@echo "🐳 Running Docker container..."
	docker run --env-file config/config.env quantum-trading-bot

# Documentation
docs:
	@echo "📚 Generating documentation..."
	@echo "Documentation is in docs/ directory"

# Pre-commit
pre-commit:
	@echo "🔍 Running pre-commit hooks..."
	pre-commit run --all-files

# Version management
version-patch:
	@echo "🏷️ Bumping patch version..."
	# Add version bumping logic here

version-minor:
	@echo "🏷️ Bumping minor version..."
	# Add version bumping logic here

version-major:
	@echo "🏷️ Bumping major version..."
	# Add version bumping logic here
