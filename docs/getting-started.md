# Getting Started

This guide will help you set up your development environment for `places-tools`.

## Prerequisites

- Python 3.14+
- [uv](https://docs.astral.sh/uv/) package manager
- A Google Maps API key with the Places API enabled

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Pitrified/places-tools.git
cd places-tools
```

### 2. Install Dependencies

```bash
# Install all dependencies (including dev tools)
uv sync --all-groups
```

### 3. Configure Credentials

Create `~/cred/places-tools/.env`:

```bash
GOOGLE_MAPS_API_KEY=your-api-key-here
```

For VSCode to load the env file automatically, ensure `.vscode/settings.json` has:

```json
"python.envFile": "/home/pmn/cred/places-tools/.env"
```

### 4. Verify Installation

```bash
uv run pytest && uv run ruff check . && uv run pyright
```

## Development Workflow

### Running Tests

```bash
uv run pytest
uv run pytest -v              # Verbose output
uv run pytest tests/models/   # Run specific test directory
```

### Code Quality

```bash
uv run ruff check .
uv run ruff format .
uv run pyright
```

### Pre-commit Hooks

```bash
# Install hooks (first time only)
uv run pre-commit install

# Run manually on all files
uv run pre-commit run --all-files
```

### Documentation

```bash
uv run mkdocs serve
```

!!! warning "Security"
    Never commit `.env` files or secrets to the repository.

## Building Documentation

```bash
# Install docs dependencies
uv sync --group docs

# Start local server with hot reload
uv run mkdocs serve

# Build static site
uv run mkdocs build
```

## Renaming the Project

Use the included renaming utility to customize the project for your needs:

```bash
uv run rename-project
```

See the [meta README](https://github.com/YOUR_USERNAME/places-tools/blob/main/meta/README.md) for detailed instructions.
