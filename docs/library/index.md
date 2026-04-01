# Library overview

`places-tools` is a Python library for working with Google Maps and Places API data. It covers the full pipeline from raw data ingestion to enriched, queryable place models.

## Modules

| Module | Purpose |
|--------|---------|
| [Models](models.md) | Canonical Pydantic models shared across all layers |
| [Takeout](takeout.md) | Parse Google Takeout CSV and GeoJSON exports |
| [Cache](cache.md) | File-backed JSON caching with optional TTL |
| [Places API](places_api.md) | HTTP clients for Find Place and Place Details |
| [Geo](geo.md) | Distance, bounding-box, and clustering utilities |

## Typical workflow

1. **Parse** a Google Takeout export into `SavedList` / `SavedPlace` models using the takeout parsers.
2. **Enrich** each `SavedPlace` into a full `Place` by resolving place IDs and fetching details from the Google Places API.
3. **Filter** and **cluster** places by bounding box, address component, or geographic proximity.
