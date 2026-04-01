"""Place Details client for the Google Places API.

Wraps the Place Details endpoint to fetch full place information and
deserialize it into the canonical ``Place`` model.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from typing import Any

import httpx
from loguru import logger as lg

from places_tools.models.address_component import AddressComponent
from places_tools.models.latlng import LatLng
from places_tools.models.opening_hours import OpeningHours
from places_tools.models.place import Place
from places_tools.places.exceptions import PlaceDetailsError
from places_tools.places.place_field import DEFAULT_FIELDS
from places_tools.places.place_field import PlaceField

if TYPE_CHECKING:
    from places_tools.cache.place_caches import PlaceCache

_PLACE_DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"


def _parse_place(data: dict[str, Any]) -> Place:
    """Deserialize a raw Place Details ``result`` dict into a ``Place``."""
    result = data.get("result", {})

    location = None
    geometry = result.get("geometry", {})
    loc = geometry.get("location")
    if loc:
        location = LatLng(lat=loc["lat"], lng=loc["lng"])

    address_components = None
    raw_ac = result.get("address_components")
    if raw_ac:
        address_components = [
            AddressComponent(
                long_name=ac["long_name"],
                short_name=ac["short_name"],
                types=ac.get("types", []),
            )
            for ac in raw_ac
        ]

    opening_hours = None
    raw_oh = result.get("opening_hours")
    if raw_oh:
        opening_hours = OpeningHours(
            open_now=raw_oh.get("open_now"),
            periods=raw_oh.get("periods"),
            weekday_text=raw_oh.get("weekday_text"),
        )

    photos = None
    raw_photos = result.get("photos")
    if raw_photos:
        photos = [p.get("photo_reference", "") for p in raw_photos]

    editorial = result.get("editorial_summary", {})
    editorial_text = editorial.get("overview") if isinstance(editorial, dict) else None

    return Place(
        place_id=result.get("place_id", ""),
        name=result.get("name", ""),
        formatted_address=result.get("formatted_address"),
        address_components=address_components,
        location=location,
        types=result.get("types"),
        rating=result.get("rating"),
        user_ratings_total=result.get("user_ratings_total"),
        price_level=result.get("price_level"),
        editorial_summary=editorial_text,
        website=result.get("website"),
        phone=result.get("international_phone_number"),
        opening_hours=opening_hours,
        photos=photos,
    )


class PlaceDetailsClient:
    """Client for the Google Place Details endpoint.

    Args:
        api_key: Google Maps API key (plain string).
        cache: Optional ``PlaceCache`` for response caching.
    """

    def __init__(
        self,
        api_key: str,
        cache: PlaceCache | None = None,
    ) -> None:
        """Initialize with API key and optional cache."""
        self._api_key = api_key
        self._cache = cache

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

        # Check cache
        if self._cache is not None:
            cached = self._cache.get(place_id, fields=field_names)
            if cached is not None:
                return _parse_place(cached)

        fields_str = ",".join(sorted(field_names))
        params = {
            "place_id": place_id,
            "fields": fields_str,
            "language": "en",
            "key": self._api_key,
        }

        response = httpx.get(_PLACE_DETAILS_URL, params=params)
        response.raise_for_status()
        data = response.json()

        status = data.get("status", "")
        if status not in {"OK", "ZERO_RESULTS"}:
            raise PlaceDetailsError(place_id, status)

        if self._cache is not None:
            self._cache.set(place_id, data, fields=field_names)

        if status == "ZERO_RESULTS":
            lg.warning(f"No details found for place_id: {place_id}")

        return _parse_place(data)
