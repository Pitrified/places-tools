"""Haversine distance calculation between two geographic points."""

import math

from places_tools.models.latlng import LatLng

_EARTH_RADIUS_KM = 6371.0


def haversine(a: LatLng, b: LatLng) -> float:
    """Calculate the great-circle distance between two points.

    Uses the Haversine formula. Pure function with no network calls.

    Args:
        a: First coordinate.
        b: Second coordinate.

    Returns:
        Distance in kilometres.
    """
    lat1 = math.radians(a.lat)
    lat2 = math.radians(b.lat)
    dlat = math.radians(b.lat - a.lat)
    dlng = math.radians(b.lng - a.lng)

    h = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlng / 2) ** 2
    )
    return 2 * _EARTH_RADIUS_KM * math.asin(math.sqrt(h))
