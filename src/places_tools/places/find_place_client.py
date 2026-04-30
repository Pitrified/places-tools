"""Find Place client for the Google Places API.

Wraps the Find Place From Text endpoint to resolve a text query into
a ``place_id``. Supports both the legacy endpoint and the Places API (New)
``places:searchText`` endpoint.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from typing import Any
from typing import Literal
from typing import Self

from loguru import logger as lg

from places_tools.places.exceptions import PlaceNotFoundError
from places_tools.places.http import build_sync_client

if TYPE_CHECKING:
    import httpx

    from places_tools.cache.place_caches import FindPlaceCache

_LEGACY_URL = "https://maps.googleapis.com/maps/api/place/findplacefromtext/json"
_NEW_URL = "https://places.googleapis.com/v1/places:searchText"

_HTTP_BAD_REQUEST = 400


class FindPlaceClient:
    """Client for the Google Places Find Place endpoint.

    Args:
        api_key: Google Maps API key (plain string).
        cache: Optional ``FindPlaceCache`` for response caching.
        api_version: Which Places API version to target.
        http_client: Optional preconfigured ``httpx.Client``. If ``None``
            a default client with timeout and retries is created and
            owned by this instance.
    """

    def __init__(
        self,
        api_key: str,
        cache: FindPlaceCache | None = None,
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

    def find(self, query: str) -> str | None:
        """Find a place ID from a text query.

        Args:
            query: Free-text place description (e.g. "Bordelaise London").

        Returns:
            The ``place_id`` string, or ``None`` if no results.

        Raises:
            PlaceNotFoundError: If the API returns an error status other
                than ``OK`` or ``ZERO_RESULTS``.
        """
        if self._cache is not None:
            cached = self._cache.get(query)
            if cached is not None:
                return self._extract_place_id(cached)

        if self._api_version == "new":
            data = self._call_new(query)
        else:
            data = self._call_legacy(query)
        return self._extract_place_id(data)

    def _call_legacy(self, query: str) -> dict[str, Any]:
        params = {
            "input": query,
            "inputtype": "textquery",
            "fields": "formatted_address,name,place_id",
            "key": self._api_key,
        }
        response = self._http.get(_LEGACY_URL, params=params)
        response.raise_for_status()
        data: dict[str, Any] = response.json()

        status = data.get("status", "")
        if status == "OK":
            if self._cache is not None:
                self._cache.set(query, data)
            return data
        if status == "ZERO_RESULTS":
            lg.warning(f"No results for query: {query}")
            if self._cache is not None:
                self._cache.set(query, data)
            return data
        raise PlaceNotFoundError(query, status)

    def _call_new(self, query: str) -> dict[str, Any]:
        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": self._api_key,
            "X-Goog-FieldMask": "places.id,places.displayName,places.formattedAddress",
        }
        body = {"textQuery": query}
        response = self._http.post(_NEW_URL, headers=headers, json=body)
        if response.status_code >= _HTTP_BAD_REQUEST:
            raise PlaceNotFoundError(query, f"HTTP {response.status_code}")
        data: dict[str, Any] = response.json()
        if not data.get("places"):
            lg.warning(f"No results for query: {query}")
        if self._cache is not None:
            self._cache.set(query, data)
        return data

    def _extract_place_id(self, data: dict[str, Any]) -> str | None:
        """Extract place_id from an API response dict for either API version."""
        if self._api_version == "new":
            places = data.get("places", [])
            if not places:
                return None
            return places[0].get("id")
        candidates = data.get("candidates", [])
        if not candidates:
            return None
        return candidates[0].get("place_id")
