"""Saved place model - a lightweight record from a Google Takeout export."""

from datetime import datetime

from pydantic import BaseModel

from places_tools.models.latlng import LatLng


class SavedPlace(BaseModel):
    """A place saved in a Google Maps list (before enrichment).

    Attributes:
        name:
            Display name of the place.
        place_id:
            Google Place ID, if known.
        url:
            Google Maps URL.
        note:
            User note attached to the saved item.
        list_name:
            Name of the list the place was saved in.
        location:
            Geographic coordinates, if available from the export.
        saved_at:
            Timestamp when the place was saved.
    """

    name: str
    place_id: str | None = None
    url: str | None = None
    note: str | None = None
    list_name: str | None = None
    location: LatLng | None = None
    saved_at: datetime | None = None
