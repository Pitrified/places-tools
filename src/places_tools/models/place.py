"""Fully enriched place model."""

from pydantic import BaseModel

from places_tools.models.address_component import AddressComponent
from places_tools.models.latlng import LatLng
from places_tools.models.opening_hours import OpeningHours


class Place(BaseModel):
    """A fully enriched place with details from the Google Places API.

    Attributes:
        place_id:
            Unique Google Place ID.
        name:
            Display name of the place.
        formatted_address:
            Human-readable address string.
        address_components:
            Structured address parts.
        location:
            Geographic coordinates.
        types:
            Place type tags from the API.
        rating:
            Average user rating (1.0 - 5.0).
        user_ratings_total:
            Total number of user ratings.
        price_level:
            Price level (0 - 4).
        editorial_summary:
            Short editorial description from Google.
        website:
            Website URL.
        phone:
            International phone number.
        opening_hours:
            Opening hours data.
        photos:
            Photo reference strings from the API.
        source_list:
            Name of the saved list this place came from.
        user_note:
            User note attached when saved.
        visited:
            Whether the user has visited this place.
    """

    place_id: str
    name: str
    formatted_address: str | None = None
    address_components: list[AddressComponent] | None = None
    location: LatLng | None = None
    types: list[str] | None = None
    rating: float | None = None
    user_ratings_total: int | None = None
    price_level: int | None = None
    editorial_summary: str | None = None
    website: str | None = None
    phone: str | None = None
    opening_hours: OpeningHours | None = None
    photos: list[str] | None = None
    source_list: str | None = None
    user_note: str | None = None
    visited: bool = False
