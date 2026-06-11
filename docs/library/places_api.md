# Places API clients

The `places_tools.places` package contains HTTP clients for the Google Places API. Both **legacy** (`/maps/api/place/...`) and **new** (`/v1/places/...`) endpoints are supported via the `api_version` flag.

Sync and async variants are provided. All clients support context-manager usage and accept a pre-built `httpx` client (handy for testing).

## Credentials

<!-- autogen by google shady helper on cloud console -->

> To get a Google Maps API key for the Places API, you must go to the Google Cloud Console, create or select a project, and enable billing for that project. Once billing is set up, navigate to the "APIs & Services" section to enable the Places API (or Places API New). After the API is enabled, you can create an API key through the "Credentials" page. It is highly recommended to restrict your API key to specific websites, apps, or IP addresses to prevent unauthorized use.

Useful links for the `trip-me-up` project:

- https://console.cloud.google.com/google/maps-apis/quotas?project=trip-me-up&api=places.googleapis.com&pageState=(%22allQuotasTable%22:(%22c%22:%5B%5D))
- https://console.cloud.google.com/google/maps-apis/credentials?walkthrough_id=maps--maps_restrict_key&project=trip-me-up

## Quick start via factories

The fastest way to get clients wired to project params (API key, cache folder, TTL) is via the factories module:

```python
from places_tools.places.factories import (
    make_find_place_client,
    make_place_details_client,
)

with make_find_place_client() as find_client:
    place_id = find_client.find("Bordelaise London")

with make_place_details_client() as details_client:
    place = details_client.get(place_id)
```

Async equivalents:

```python
from places_tools.places.factories import (
    make_async_find_place_client,
    make_async_place_details_client,
)

async with make_async_find_place_client() as find_client:
    place_id = await find_client.find("Bordelaise London")
```

## FindPlaceClient

Resolves a text query to a `place_id` using the Find Place / Text Search endpoint.

```python
from places_tools.places.find_place_client import FindPlaceClient

client = FindPlaceClient(api_key="YOUR_KEY")
place_id = client.find("Bordelaise London")
```

Returns `None` for zero results. Raises `PlaceNotFoundError` for API errors (e.g. `REQUEST_DENIED`).

Constructor parameters:

- `api_key` - Google API key.
- `cache` - optional `FindPlaceCache`.
- `api_version` - `"legacy"` or `"new"` (default `"legacy"`).
- `http_client` - optional pre-built `httpx.Client`. If omitted, a default client with a 10 s timeout and 3 transport-level retries is built.

## PlaceDetailsClient

Fetches full details for a known `place_id` and returns a typed `Place` model.

```python
from places_tools.places.place_details_client import PlaceDetailsClient
from places_tools.places.place_field import PlaceField

client = PlaceDetailsClient(api_key="YOUR_KEY")
place = client.get(
    "ChIJabc123",
    fields=frozenset({PlaceField.NAME, PlaceField.RATING}),
)
```

When `api_version="new"` the field set is automatically translated to the New Places API field-mask format (`displayName`, `regularOpeningHours`, etc.) and sent via the `X-Goog-FieldMask` header.

## Async clients

`AsyncFindPlaceClient` and `AsyncPlaceDetailsClient` mirror the sync API exactly but use `httpx.AsyncClient`:

```python
from places_tools.places.async_place_details_client import AsyncPlaceDetailsClient

async with AsyncPlaceDetailsClient(api_key="YOUR_KEY") as client:
    place = await client.get("ChIJabc123")
```

## Batch enrichment

`enrich_saved_places()` (sync) and `aenrich_saved_places()` (async) take a list of `SavedPlace` entries and convert them into a structured `EnrichResult`:

```python
from places_tools.places.enrich import enrich_saved_places

result = enrich_saved_places(
    saved_places,
    find_client=find_client,
    details_client=details_client,
    rate_limit_delay=0.1,
)

print(f"enriched: {len(result.enriched)}, failed: {len(result.failed)}")
for failure in result.failed:
    print(failure.saved_place.name, failure.reason, failure.detail)
```

`source_list` and `user_note` are carried over from the original `SavedPlace` via `Place.model_copy(...)`. Failures are recorded in `result.failed` with one of these reasons:

- `not_found` - the API returned a hard error during find.
- `zero_results` - the find query had no candidates and no `place_id` was already present.
- `details_error` - the details fetch failed.

## PlaceField enum

`PlaceField` is a `StrEnum` listing all supported legacy Places API field names. `DEFAULT_FIELDS` covers the fields needed to populate the canonical `Place` model. The clients translate to / from the New Places API field-mask format internally.
