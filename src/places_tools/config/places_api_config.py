"""Places API configuration model.

Defines the shape of settings for the Google Places API client.
Never reads environment variables - that belongs in
``PlacesApiParams``.

See Also:
    ``PlacesApiParams`` in ``src/places_tools/params/places_api_params.py``
"""

from typing import Literal

from pydantic import Field
from pydantic import SecretStr

from places_tools.data_models.basemodel_kwargs import BaseModelKwargs


class PlacesApiConfig(BaseModelKwargs):
    """Configuration for the Google Places API client.

    Attributes:
        api_key:
            Google Maps API key, stored as ``SecretStr`` to prevent
            accidental logging.
        api_version:
            Which Places API version to target.
        rate_limit_delay:
            Seconds to wait between consecutive API requests.
    """

    api_key: SecretStr
    api_version: Literal["legacy", "new"] = "legacy"
    rate_limit_delay: float = Field(default=0.1, ge=0.0)
