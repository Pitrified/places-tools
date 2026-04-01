"""Saved list model - a named collection of saved places."""

from pydantic import BaseModel

from places_tools.models.saved_place import SavedPlace


class SavedList(BaseModel):
    """A named list of saved places from a Google Takeout export.

    Attributes:
        name:
            Name of the list (e.g. "Want to go", "Favourites").
        places:
            Places in this list.
    """

    name: str
    places: list[SavedPlace]
