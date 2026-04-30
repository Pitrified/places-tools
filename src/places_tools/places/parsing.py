"""Shared response parsing for Place Details responses.

Handles both the legacy and the New Places API response shapes and
returns a canonical :class:`Place` model.
"""

from __future__ import annotations

from typing import Any
from typing import Literal

from places_tools.models.address_component import AddressComponent
from places_tools.models.latlng import LatLng
from places_tools.models.opening_hours import OpeningHours
from places_tools.models.place import Place


def parse_legacy_place(data: dict[str, Any]) -> Place:
    """Deserialize a legacy Place Details ``result`` dict into a ``Place``."""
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


def parse_new_place(data: dict[str, Any]) -> Place:
    """Deserialize a Places API (New) response dict into a ``Place``.

    The New API returns the place at the top level (no ``result`` wrapper)
    and uses camelCase field names. See the Places API (New) reference at
    https://developers.google.com/maps/documentation/places/web-service/reference/rest/v1/places.
    """
    location = None
    loc = data.get("location")
    if loc:
        # New API uses ``latitude`` / ``longitude``.
        location = LatLng(lat=loc["latitude"], lng=loc["longitude"])

    address_components = None
    raw_ac = data.get("addressComponents")
    if raw_ac:
        address_components = [
            AddressComponent(
                long_name=ac.get("longText", ""),
                short_name=ac.get("shortText", ""),
                types=ac.get("types", []),
            )
            for ac in raw_ac
        ]

    opening_hours = None
    raw_oh = data.get("regularOpeningHours") or data.get("currentOpeningHours")
    if raw_oh:
        opening_hours = OpeningHours(
            open_now=raw_oh.get("openNow"),
            periods=raw_oh.get("periods"),
            weekday_text=raw_oh.get("weekdayDescriptions"),
        )

    photos = None
    raw_photos = data.get("photos")
    if raw_photos:
        photos = [p.get("name", "") for p in raw_photos]

    display_name = data.get("displayName") or {}
    name = display_name.get("text", "") if isinstance(display_name, dict) else ""

    editorial = data.get("editorialSummary") or {}
    editorial_text = editorial.get("text") if isinstance(editorial, dict) else None

    # Price level in New API is an enum string (PRICE_LEVEL_INEXPENSIVE, ...).
    price_level_map = {
        "PRICE_LEVEL_FREE": 0,
        "PRICE_LEVEL_INEXPENSIVE": 1,
        "PRICE_LEVEL_MODERATE": 2,
        "PRICE_LEVEL_EXPENSIVE": 3,
        "PRICE_LEVEL_VERY_EXPENSIVE": 4,
    }
    price_level_raw = data.get("priceLevel")
    price_level = price_level_map.get(price_level_raw) if price_level_raw else None

    return Place(
        place_id=data.get("id", ""),
        name=name,
        formatted_address=data.get("formattedAddress"),
        address_components=address_components,
        location=location,
        types=data.get("types"),
        rating=data.get("rating"),
        user_ratings_total=data.get("userRatingCount"),
        price_level=price_level,
        editorial_summary=editorial_text,
        website=data.get("websiteUri"),
        phone=data.get("internationalPhoneNumber"),
        opening_hours=opening_hours,
        photos=photos,
    )


def parse_place(
    data: dict[str, Any],
    api_version: Literal["legacy", "new"] = "legacy",
) -> Place:
    """Dispatch to the legacy or New API parser based on ``api_version``."""
    if api_version == "new":
        return parse_new_place(data)
    return parse_legacy_place(data)
