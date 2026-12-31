# Contributing to Portman

Thank you for your interest in contributing to Portman!

## Development Setup

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .[dev]
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
```

## Architecture

- `src/portman/core/`: OS-agnostic discovery, inspection, availability, normalization, safety, and termination logic. Must not print to stdout or prompt interactively.
- `src/portman/platforms/`: Windows, Linux, and macOS adapters.
- `src/portman/output/`: Rich table, JSON, and TSV formatters.
- `src/portman/cli.py`: Typer CLI entrypoints.
- `website/`: Next.js + TypeScript + Tailwind CSS public documentation and simulated demo.

## Quality Checks

```bash
ruff format --check src tests
ruff check src tests
mypy src
pytest --cov=portman
```

## Pull Request Workflow

1. Create a feature branch from `main`.
2. Add unit, security, or integration tests for your changes.
3. Ensure all linters, type checks, and tests pass without disabling safety checks.
4. Open a pull request describing the change and verification performed.
