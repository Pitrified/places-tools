"""Cache configuration model.

Defines the shape of cache settings. Never reads environment variables.
"""

from pathlib import Path

from pydantic import Field

from places_tools.data_models.basemodel_kwargs import BaseModelKwargs


class CacheConfig(BaseModelKwargs):
    """Configuration for the HTTP caching layer.

    Attributes:
        cache_fol:
            Root folder for cached responses.
        ttl_seconds:
            Time-to-live in seconds. ``None`` means entries never expire.
    """

    cache_fol: Path
    ttl_seconds: int | None = Field(default=None, ge=0)
