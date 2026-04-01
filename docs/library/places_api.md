# Places API clients

The `places_tools.places` package contains HTTP clients for the Google Places API.

## FindPlaceClient

Resolves a text query to a `place_id` using the Find Place endpoint.

```python
from places_tools.places.find_place_client import FindPlaceClient

client = FindPlaceClient(api_key="YOUR_KEY")
place_id = client.find("Bordelaise London")
# Returns "ChIJ..." or None for zero results
```

Raises `PlaceNotFoundError` for API errors (e.g. `REQUEST_DENIED`). Returns `None` when the query yields zero results.

## PlaceDetailsClient

Fetches full details for a known `place_id` and returns a `Place` model.

```python
from places_tools.places.place_details_client import PlaceDetailsClient

client = PlaceDetailsClient(api_key="YOUR_KEY")
place = client.get("ChIJabc123")
print(place.name, place.rating, place.location)
```

Accepts an optional `fields` parameter (frozenset of `PlaceField` values) to limit which fields are requested.

## Batch enrichment

`enrich_saved_places()` takes a list of `SavedPlace` entries and enriches them into full `Place` objects. It resolves missing `place_id` values via `FindPlaceClient`, fetches details via `PlaceDetailsClient`, and copies `source_list` / `user_note` from the original saved place. Failures are logged and skipped.

```python
from places_tools.places.enrich import enrich_saved_places

places = enrich_saved_places(
    saved_places,
    find_client=find_client,
    details_client=details_client,
    rate_limit_delay=0.1,
)
```

## PlaceField enum

`PlaceField` is a `StrEnum` listing all supported Google Places API field names. `DEFAULT_FIELDS` is a frozenset covering the fields needed to populate the canonical `Place` model.
