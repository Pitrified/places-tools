"""Geographic coordinate model."""

from pydantic import BaseModel


class LatLng(BaseModel):
    """A geographic coordinate pair.

    Attributes:
        lat:
            Latitude in decimal degrees.
        lng:
            Longitude in decimal degrees.
    """

    lat: float
    lng: float
