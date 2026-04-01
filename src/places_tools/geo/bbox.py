"""Bounding-box filter for places."""

from pydantic import BaseModel

from places_tools.models.latlng import LatLng
from places_tools.models.place import Place


class BoundingBox(BaseModel):
    """An axis-aligned geographic bounding box.

    Attributes:
        sw:
            South-west corner (minimum lat/lng).
        ne:
            North-east corner (maximum lat/lng).
    """

    sw: LatLng
    ne: LatLng


def filter_by_bbox(places: list[Place], bbox: BoundingBox) -> list[Place]:
    """Filter places to those within a bounding box.

    Places without a ``location`` are excluded.

    Args:
        places: Places to filter.
        bbox: The bounding box.

    Returns:
        Places whose location falls within the box (inclusive).
    """
    return [
        p
        for p in places
        if p.location is not None
        and bbox.sw.lat <= p.location.lat <= bbox.ne.lat
        and bbox.sw.lng <= p.location.lng <= bbox.ne.lng
    ]
