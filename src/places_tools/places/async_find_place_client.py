"""Async variant of :class:`FindPlaceClient`.

Mirrors the sync client but uses ``httpx.AsyncClient`` under the hood.
Useful for batch enrichment from FastAPI endpoints or worker tasks.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from typing import Any
from typing import Literal
from typing import Self

from loguru import logger as lg

from places_tools.places.exceptions import PlaceNotFoundError
from places_tools.places.http import build_async_client

if TYPE_CHECKING:
    import httpx

    from places_tools.cache.place_caches import FindPlaceCache

_LEGACY_URL = "https://maps.googleapis.com/maps/api/place/findplacefromtext/json"
_NEW_URL = "https://places.googleapis.com/v1/places:searchText"

_HTTP_BAD_REQUEST = 400


class AsyncFindPlaceClient:
    """Async client for the Google Places Find Place endpoint.

    Args:
        api_key: Google Maps API key (plain string).
        cache: Optional ``FindPlaceCache`` for response caching.
        api_version: Which Places API version to target.
        http_client: Optional preconfigured ``httpx.AsyncClient``.
    """

    def __init__(
        self,
        api_key: str,
        cache: FindPlaceCache | None = None,
        api_version: Literal["legacy", "new"] = "legacy",
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        """Initialize with API key, optional cache, and async HTTP client."""
        self._api_key = api_key
        self._cache = cache
        self._api_version: Literal["legacy", "new"] = api_version
        self._http = http_client if http_client is not None else build_async_client()
        self._owns_http = http_client is None

    async def aclose(self) -> None:
        """Close the underlying HTTP client if owned by this instance."""
        if self._owns_http:
            await self._http.aclose()

    async def __aenter__(self) -> Self:
        """Enter async context manager."""
        return self

    async def __aexit__(self, *_exc: object) -> None:
        """Exit async context manager and close the HTTP client if owned."""
        await self.aclose()

    async def find(self, query: str) -> str | None:
        """Find a place ID from a text query.

        Args:
            query: Free-text place description.

        Returns:
            The ``place_id`` string, or ``None`` if no results.

        Raises:
            PlaceNotFoundError: For non-OK / non-zero-results statuses.
        """
        if self._cache is not None:
            cached = self._cache.get(query)
            if cached is not None:
                return self._extract_place_id(cached)

        if self._api_version == "new":
            data = await self._call_new(query)
        else:
            data = await self._call_legacy(query)
        return self._extract_place_id(data)

    async def _call_legacy(self, query: str) -> dict[str, Any]:
        params = {
            "input": query,
            "inputtype": "textquery",
            "fields": "formatted_address,name,place_id",
            "key": self._api_key,
        }
        response = await self._http.get(_LEGACY_URL, params=params)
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

    async def _call_new(self, query: str) -> dict[str, Any]:
        headers = {
            "Content-Type": "application/json",
            "X-Goog-Api-Key": self._api_key,
            "X-Goog-FieldMask": "places.id,places.displayName,places.formattedAddress",
        }
        body = {"textQuery": query}
        response = await self._http.post(_NEW_URL, headers=headers, json=body)
        if response.status_code >= _HTTP_BAD_REQUEST:
            raise PlaceNotFoundError(query, f"HTTP {response.status_code}")
        data: dict[str, Any] = response.json()
        if not data.get("places"):
            lg.warning(f"No results for query: {query}")
        if self._cache is not None:
            self._cache.set(query, data)
        return data

    def _extract_place_id(self, data: dict[str, Any]) -> str | None:
        if self._api_version == "new":
            places = data.get("places", [])
            if not places:
                return None
            return places[0].get("id")
        candidates = data.get("candidates", [])
        if not candidates:
            return None
        return candidates[0].get("place_id")
