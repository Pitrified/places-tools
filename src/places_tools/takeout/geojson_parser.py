"""GeoJSON parser for Google Takeout saved places exports.

Parses ``Saved Places.json`` (GeoJSON FeatureCollection) from Google Takeout
into ``SavedPlace`` / ``SavedList`` models, extracting coordinates directly.
"""

import json
from pathlib import Path
from typing import Any

from loguru import logger as lg

from places_tools.models.latlng import LatLng
from places_tools.models.saved_list import SavedList
from places_tools.models.saved_place import SavedPlace
from places_tools.takeout.url_utils import extract_place_id_from_url


def _parse_feature(feature: dict[str, Any], list_name: str) -> SavedPlace | None:
    """Convert a single GeoJSON Feature into a SavedPlace.

    Args:
        feature: A GeoJSON Feature dict.
        list_name: Name for the list context.

    Returns:
        A ``SavedPlace`` or ``None`` if the feature lacks a name.
    """
    props = feature.get("properties", {})
    geometry = feature.get("geometry", {})

    # Google Takeout GeoJSON nests the place data under ``location`` for
    # newer exports; older exports put it at the property top level.
    nested = props.get("location") or {}
    name = props.get("name") or props.get("Title") or nested.get("name")
    if not name:
        return None

    url = (
        props.get("google_maps_url")
        or props.get("Google Maps URL")
        or props.get("Google Maps URL ")
    )

    location = None
    coords = geometry.get("coordinates")
    if coords and len(coords) >= 2:  # noqa: PLR2004
        # GeoJSON uses [lng, lat] order
        location = LatLng(lat=coords[1], lng=coords[0])

    return SavedPlace(
        name=name,
        place_id=extract_place_id_from_url(url),
        url=url,
        location=location,
        list_name=list_name,
    )


def parse_geojson(
    path: Path,
    list_name: str | None = None,
) -> SavedList:
    """Parse a Google Takeout GeoJSON file into a ``SavedList``.

    Args:
        path: Path to the GeoJSON file.
        list_name: Name for the resulting list. Defaults to the file stem.

    Returns:
        A ``SavedList`` containing parsed ``SavedPlace`` entries.
    """
    resolved_name = list_name or path.stem

    raw = json.loads(path.read_text(encoding="utf-8"))
    features: list[dict[str, Any]] = raw.get("features", [])

    places: list[SavedPlace] = []
    for feature in features:
        place = _parse_feature(feature, resolved_name)
        if place is not None:
            places.append(place)

    lg.info(f"Parsed {len(places)} places from GeoJSON: {path.name}")
    return SavedList(name=resolved_name, places=places)
