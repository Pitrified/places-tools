"""Async variant of :class:`PlaceDetailsClient`."""

from __future__ import annotations

from typing import TYPE_CHECKING
from typing import Any
from typing import Literal
from typing import Self

from loguru import logger as lg

from places_tools.places.exceptions import PlaceDetailsError
from places_tools.places.http import build_async_client
from places_tools.places.parsing import parse_place
from places_tools.places.place_details_client import _to_new_field_mask
from places_tools.places.place_field import DEFAULT_FIELDS
from places_tools.places.place_field import PlaceField

if TYPE_CHECKING:
    import httpx

    from places_tools.cache.place_caches import PlaceCache
    from places_tools.models.place import Place

_LEGACY_URL = "https://maps.googleapis.com/maps/api/place/details/json"
_NEW_URL_TEMPLATE = "https://places.googleapis.com/v1/places/{place_id}"

_HTTP_BAD_REQUEST = 400


class AsyncPlaceDetailsClient:
    """Async client for the Google Place Details endpoint.

    Args:
        api_key: Google Maps API key (plain string).
        cache: Optional ``PlaceCache`` for response caching.
        api_version: Which Places API version to target.
        http_client: Optional preconfigured ``httpx.AsyncClient``.
    """

    def __init__(
        self,
        api_key: str,
        cache: PlaceCache | None = None,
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

    async def get(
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
            data = await self._call_new(place_id, field_names)
        else:
            data = await self._call_legacy(place_id, field_names)

        if self._cache is not None:
            self._cache.set(place_id, data, fields=field_names)

        return parse_place(data, api_version=self._api_version)

    async def _call_legacy(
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
        response = await self._http.get(_LEGACY_URL, params=params)
        response.raise_for_status()
        data: dict[str, Any] = response.json()

        status = data.get("status", "")
        if status not in {"OK", "ZERO_RESULTS"}:
            raise PlaceDetailsError(place_id, status)

        if status == "ZERO_RESULTS":
            lg.warning(f"No details found for place_id: {place_id}")
        return data

    async def _call_new(
        self,
        place_id: str,
        field_names: frozenset[str],
    ) -> dict[str, Any]:
        headers = {
            "X-Goog-Api-Key": self._api_key,
            "X-Goog-FieldMask": _to_new_field_mask(field_names),
        }
        url = _NEW_URL_TEMPLATE.format(place_id=place_id)
        response = await self._http.get(url, headers=headers)
        if response.status_code >= _HTTP_BAD_REQUEST:
            raise PlaceDetailsError(place_id, f"HTTP {response.status_code}")
        data: dict[str, Any] = response.json()
        return data
