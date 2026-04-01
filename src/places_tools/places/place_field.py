"""Places API field enum and default field sets.

The enum values are the exact field strings accepted by the legacy
Google Places API (Place Details).
"""

from enum import StrEnum


class PlaceField(StrEnum):
    """Field identifiers for the Google Places API.

    Values match the exact parameter names used by the legacy Place
    Details endpoint.
    """

    # Basic fields
    ADDRESS_COMPONENTS = "address_components"
    ADR_ADDRESS = "adr_address"
    BUSINESS_STATUS = "business_status"
    FORMATTED_ADDRESS = "formatted_address"
    GEOMETRY = "geometry"
    ICON = "icon"
    ICON_MASK_BASE_URI = "icon_mask_base_uri"
    ICON_BACKGROUND_COLOR = "icon_background_color"
    NAME = "name"
    PHOTO = "photo"
    PLACE_ID = "place_id"
    PLUS_CODE = "plus_code"
    TYPES = "types"
    URL = "url"
    UTC_OFFSET = "utc_offset"
    VICINITY = "vicinity"

    # Contact fields
    FORMATTED_PHONE_NUMBER = "formatted_phone_number"
    INTERNATIONAL_PHONE_NUMBER = "international_phone_number"
    OPENING_HOURS = "opening_hours"
    WEBSITE = "website"

    # Atmosphere fields
    EDITORIAL_SUMMARY = "editorial_summary"
    PRICE_LEVEL = "price_level"
    RATING = "rating"
    REVIEWS = "reviews"
    USER_RATINGS_TOTAL = "user_ratings_total"


DEFAULT_FIELDS: frozenset[PlaceField] = frozenset(
    {
        PlaceField.ADDRESS_COMPONENTS,
        PlaceField.FORMATTED_ADDRESS,
        PlaceField.GEOMETRY,
        PlaceField.NAME,
        PlaceField.PLACE_ID,
        PlaceField.TYPES,
        PlaceField.RATING,
        PlaceField.USER_RATINGS_TOTAL,
        PlaceField.PRICE_LEVEL,
        PlaceField.EDITORIAL_SUMMARY,
        PlaceField.WEBSITE,
        PlaceField.INTERNATIONAL_PHONE_NUMBER,
        PlaceField.OPENING_HOURS,
        PlaceField.PHOTO,
    }
)
