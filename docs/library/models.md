# Models

The `places_tools.models` package contains canonical Pydantic models used across all layers of the library.

## Core types

**`LatLng`** - A latitude/longitude pair. Used in `Place.location`, `BoundingBox`, and clustering.

**`AddressComponent`** - Mirrors the Google Places API `address_component` structure: `long_name`, `short_name`, and a list of `types` (e.g. `locality`, `country`).

**`OpeningHours`** - Optional opening status (`open_now`) and `weekday_text` strings.

## Place models

**`SavedPlace`** - A lightweight entry parsed from a Google Takeout export. Required field: `name`. Optional: `place_id`, `url`, `note`, `list_name`, `location`, `saved_at`.

**`Place`** - A fully enriched place with all details returned by the Places API. Required: `place_id`, `name`. Optional fields cover `location`, `formatted_address`, `types`, `rating`, `user_ratings_total`, `price_level`, `website`, `phone`, `photos`, `address_components`, `opening_hours`, `editorial_summary`, and provenance fields (`source_list`, `user_note`, `visited`).

**`SavedList`** - A named collection of `SavedPlace` entries (e.g. one per Google Maps list).

## Geo models

**`Neighbourhood`** - A cluster of `Place` objects sharing geographic proximity. Contains `name`, `center: LatLng`, and `members: list[Place]`.
