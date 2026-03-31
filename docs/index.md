# places-tools

`places-tools` is an installable Python library for working with Google Maps
and Places API data.

## Features

- **Google Takeout parsing**: reads both CSV and GeoJSON exports into typed Pydantic models.
- **Places API client**: typed `FindPlaceClient` and `PlaceDetailsClient` with caching and TTL.
- **Canonical data models**: `Place`, `SavedPlace`, `SavedList`, `LatLng`, `Neighbourhood`.
- **Geo utilities**: haversine distance, bounding-box filtering, neighbourhood clustering.
- **Modern tooling**: Python 3.14, uv, ruff, pyright, pytest, MkDocs.

## Quick Start

```bash
# Install dependencies
uv sync --all-groups

# Set up credentials
cp nokeys.env ~/cred/places-tools/.env
# Edit the file and add your GOOGLE_MAPS_API_KEY

# Run tests
uv run pytest

# Start documentation server
uv run mkdocs serve
```

## Project Structure

```
places-tools/
├── src/places_tools/
│   ├── models/       # Place, SavedPlace, SavedList, LatLng, Neighbourhood
│   ├── takeout/      # CSV and GeoJSON Takeout parsers
│   ├── cache/        # CacheStore[T] with TTL
│   ├── places/       # FindPlaceClient, PlaceDetailsClient
│   ├── geo/          # Haversine, bounding-box, clustering
│   ├── config/       # Pydantic config models
│   └── params/       # PlacesToolsParams singleton
├── tests/
├── docs/
└── scratch_space/
```

## Next Steps

- [Getting Started](getting-started.md) - Set up your development environment
- [Guides](guides/uv.md) - Learn about the tools used in this project
- [API Reference](reference/) - Explore the codebase
