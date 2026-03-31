# places-tools

An installable Python library for working with Google Maps and Places API data.
Provides utilities for parsing Google Takeout exports (CSV and GeoJSON), fetching
and caching enriched place details, canonical Pydantic models for places and saved
lists, and geo utilities (haversine distance, bounding-box filtering, neighbourhood
clustering).

## Installation

Setup [`uv`](https://docs.astral.sh/uv/getting-started/installation/), then:

```bash
uv sync --all-groups
```

## Docs

Docs are available at [https://pitrified.github.io/places-tools/](https://pitrified.github.io/places-tools/).

## Setup

### Environment Variables

Create `~/cred/places-tools/.env` with:

```bash
GOOGLE_MAPS_API_KEY=your-api-key-here
```

For VSCode to load the env file automatically, add to `.vscode/settings.json`:

```json
"python.envFile": "/home/pmn/cred/places-tools/.env"
```

### Pre-commit

```bash
uv run pre-commit install
```

### Verification

```bash
uv run pytest && uv run ruff check . && uv run pyright
```
