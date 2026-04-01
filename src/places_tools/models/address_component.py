"""Address component model from the Google Places API."""

from pydantic import BaseModel


class AddressComponent(BaseModel):
    """A single address component returned by the Places API.

    Attributes:
        long_name:
            Full text description of the address component (e.g. "London").
        short_name:
            Abbreviated form, where available (e.g. "GB").
        types:
            Place type tags from the API (e.g. ``["locality", "political"]``).
    """

    long_name: str
    short_name: str
    types: list[str]
