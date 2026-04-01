"""Find Place client for the Google Places API.

Wraps the Find Place From Text endpoint to resolve a text query into
a ``place_id``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import quote

import httpx
from loguru import logger as lg

from places_tools.places.exceptions import PlaceNotFoundError

if TYPE_CHECKING:
    from places_tools.cache.place_caches import FindPlaceCache

_FIND_PLACE_URL = "https://maps.googleapis.com/maps/api/place/findplacefromtext/json"


class FindPlaceClient:
    """Client for the Google Places Find Place From Text endpoint.

    Args:
        api_key: Google Maps API key (plain string).
        cache: Optional ``FindPlaceCache`` for response caching.
    """

    def __init__(
        self,
        api_key: str,
        cache: FindPlaceCache | None = None,
    ) -> None:
        """Initialize with API key and optional cache."""
        self._api_key = api_key
        self._cache = cache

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
        # Check cache first
        if self._cache is not None:
            cached = self._cache.get(query)
            if cached is not None:
                return self._extract_place_id(cached)

        params = {
            "input": quote(query),
            "inputtype": "textquery",
            "fields": "formatted_address,name,place_id",
            "key": self._api_key,
        }

        response = httpx.get(_FIND_PLACE_URL, params=params)
        response.raise_for_status()
        data = response.json()

        status = data.get("status", "")
        if status == "OK":
            if self._cache is not None:
                self._cache.set(query, data)
            return self._extract_place_id(data)
        if status == "ZERO_RESULTS":
            lg.warning(f"No results for query: {query}")
            if self._cache is not None:
                self._cache.set(query, data)
            return None

        raise PlaceNotFoundError(query, status)

    @staticmethod
    def _extract_place_id(data: dict) -> str | None:
        """Extract place_id from an API response dict."""
        candidates = data.get("candidates", [])
        if not candidates:
            return None
        return candidates[0].get("place_id")
