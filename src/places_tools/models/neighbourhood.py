"""Neighbourhood model for clustered places."""

from pydantic import BaseModel

from places_tools.models.latlng import LatLng
from places_tools.models.place import Place


class Neighbourhood(BaseModel):
    """A cluster of nearby places sharing a geographic area.

    Attributes:
        name:
            Display name of the neighbourhood or locality.
        center:
            Geographic center of the cluster.
        members:
            Places belonging to this neighbourhood.
    """

    name: str
    center: LatLng
    members: list[Place]
