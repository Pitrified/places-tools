"""Place Details client for the Google Places API.

Wraps the Place Details endpoint to fetch full place information and
deserialize it into the canonical ``Place`` model. Supports both the
legacy endpoint and the Places API (New) ``places/{id}`` endpoint.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from typing import Any
from typing import Literal
from typing import Self

from loguru import logger as lg

from places_tools.places.exceptions import PlaceDetailsError
from places_tools.places.http import build_sync_client
from places_tools.places.parsing import parse_place
from places_tools.places.place_field import DEFAULT_FIELDS
from places_tools.places.place_field import PlaceField

if TYPE_CHECKING:
    import httpx

    from places_tools.cache.place_caches import PlaceCache
    from places_tools.models.place import Place

_LEGACY_URL = "https://maps.googleapis.com/maps/api/place/details/json"
_NEW_URL_TEMPLATE = "https://places.googleapis.com/v1/places/{place_id}"

_HTTP_BAD_REQUEST = 400

# Map legacy field names to Places API (New) field-mask names.
_NEW_FIELD_MASK_MAP: dict[str, str] = {
    "place_id": "id",
    "name": "displayName",
    "formatted_address": "formattedAddress",
    "address_components": "addressComponents",
    "geometry": "location",
    "types": "types",
    "rating": "rating",
    "user_ratings_total": "userRatingCount",
    "price_level": "priceLevel",
    "editorial_summary": "editorialSummary",
    "website": "websiteUri",
    "international_phone_number": "internationalPhoneNumber",
    "formatted_phone_number": "nationalPhoneNumber",
    "opening_hours": "regularOpeningHours",
    "photo": "photos",
}


def _to_new_field_mask(legacy_fields: frozenset[str]) -> str:
    """Convert a set of legacy field names into a New API field mask string."""
    mapped: set[str] = set()
    for f in legacy_fields:
        new = _NEW_FIELD_MASK_MAP.get(f)
        if new is not None:
            mapped.add(new)
    if not mapped:
        # Fallback: at minimum request the place id and display name.
        mapped = {"id", "displayName"}
    return ",".join(sorted(mapped))


class PlaceDetailsClient:
    """Client for the Google Place Details endpoint.

    Args:
        api_key: Google Maps API key (plain string).
        cache: Optional ``PlaceCache`` for response caching.
        api_version: Which Places API version to target.
        http_client: Optional preconfigured ``httpx.Client``. If ``None``
            a default client with timeout and retries is created and
            owned by this instance.
    """

    def __init__(
        self,
        api_key: str,
        cache: PlaceCache | None = None,
        api_version: Literal["legacy", "new"] = "legacy",
        http_client: httpx.Client | None = None,
    ) -> None:
        """Initialize with API key, optional cache, and HTTP client."""
        self._api_key = api_key
        self._cache = cache
        self._api_version: Literal["legacy", "new"] = api_version
        self._http = http_client if http_client is not None else build_sync_client()
        self._owns_http = http_client is None

    def close(self) -> None:
        """Close the underlying HTTP client if owned by this instance."""
        if self._owns_http:
            self._http.close()

    def __enter__(self) -> Self:
        """Enter context manager."""
        return self

    def __exit__(self, *_exc: object) -> None:
        """Exit context manager and close the HTTP client if owned."""
        self.close()

    def get(
        self,
        place_id: str,
        fields: frozenset[PlaceField] = DEFAULT_FIELDS,
    ) -> Place:
        """Fetch place details and return a ``Place`` model.

        Args:
            place_id: Google Place ID.
            fields: Set of fields to request. Defaults to ``DEFAULT_FIELDS``.

        Returns:
            A fully populated ``Place`` instance.

        Raises:
            PlaceDetailsError: If the API returns an error status.
        """
        field_names = frozenset(f.value for f in fields)

        if self._cache is not None:
            cached = self._cache.get(place_id, fields=field_names)
            if cached is not None:
                return parse_place(cached, api_version=self._api_version)

        if self._api_version == "new":
            data = self._call_new(place_id, field_names)
        else:
            data = self._call_legacy(place_id, field_names)

        if self._cache is not None:
            self._cache.set(place_id, data, fields=field_names)

        return parse_place(data, api_version=self._api_version)

    def _call_legacy(
        self,
        place_id: str,
        field_names: frozenset[str],
    ) -> dict[str, Any]:
        fields_str = ",".join(sorted(field_names))
        params = {
            "place_id": place_id,
            "fields": fields_str,
            "language": "en",
            "key": self._api_key,
        }
        response = self._http.get(_LEGACY_URL, params=params)
        response.raise_for_status()
        data: dict[str, Any] = response.json()

        status = data.get("status", "")
        if status not in {"OK", "ZERO_RESULTS"}:
            raise PlaceDetailsError(place_id, status)

        if status == "ZERO_RESULTS":
            lg.warning(f"No details found for place_id: {place_id}")
        return data

    def _call_new(
        self,
        place_id: str,
        field_names: frozenset[str],
    ) -> dict[str, Any]:
        headers = {
            "X-Goog-Api-Key": self._api_key,
            "X-Goog-FieldMask": _to_new_field_mask(field_names),
        }
        url = _NEW_URL_TEMPLATE.format(place_id=place_id)
        response = self._http.get(url, headers=headers)
        if response.status_code >= _HTTP_BAD_REQUEST:
            raise PlaceDetailsError(place_id, f"HTTP {response.status_code}")
        data: dict[str, Any] = response.json()
        return data
