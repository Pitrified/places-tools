"""Factory functions to build Places API clients from project params.

These helpers wire together :class:`PlacesApiParams` and :class:`CacheParams`
so callers can obtain ready-to-use clients without manually wiring the
API key, cache folder, and TTL each time::

    from places_tools.places.factories import (
        make_find_place_client,
        make_place_details_client,
    )

    find_client = make_find_place_client()
    details_client = make_place_details_client()
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from places_tools.cache.place_caches import FindPlaceCache
from places_tools.cache.place_caches import PlaceCache
from places_tools.params.places_tools_params import get_cache_params
from places_tools.params.places_tools_params import get_places_api_params
from places_tools.places.find_place_client import FindPlaceClient
from places_tools.places.place_details_client import PlaceDetailsClient

if TYPE_CHECKING:
    from places_tools.places.async_find_place_client import AsyncFindPlaceClient
    from places_tools.places.async_place_details_client import AsyncPlaceDetailsClient


def _build_find_cache() -> FindPlaceCache:
    """Build a ``FindPlaceCache`` from the cache params."""
    cache_cfg = get_cache_params().to_config()
    return FindPlaceCache(
        cache_fol=cache_cfg.cache_fol / "find_place",
        ttl_seconds=cache_cfg.ttl_seconds,
    )


def _build_place_cache() -> PlaceCache:
    """Build a ``PlaceCache`` from the cache params."""
    cache_cfg = get_cache_params().to_config()
    return PlaceCache(
        cache_fol=cache_cfg.cache_fol / "place_details",
        ttl_seconds=cache_cfg.ttl_seconds,
    )


def make_find_place_client(
    *,
    use_cache: bool = True,
) -> FindPlaceClient:
    """Build a ``FindPlaceClient`` wired to project params.

    Args:
        use_cache: Whether to attach a :class:`FindPlaceCache`.

    Returns:
        A configured :class:`FindPlaceClient`.
    """
    api_cfg = get_places_api_params().to_config()
    return FindPlaceClient(
        api_key=api_cfg.api_key.get_secret_value(),
        cache=_build_find_cache() if use_cache else None,
        api_version=api_cfg.api_version,
    )


def make_place_details_client(
    *,
    use_cache: bool = True,
) -> PlaceDetailsClient:
    """Build a ``PlaceDetailsClient`` wired to project params.

    Args:
        use_cache: Whether to attach a :class:`PlaceCache`.

    Returns:
        A configured :class:`PlaceDetailsClient`.
    """
    api_cfg = get_places_api_params().to_config()
    return PlaceDetailsClient(
        api_key=api_cfg.api_key.get_secret_value(),
        cache=_build_place_cache() if use_cache else None,
        api_version=api_cfg.api_version,
    )


def make_async_find_place_client(
    *,
    use_cache: bool = True,
) -> AsyncFindPlaceClient:
    """Build an :class:`AsyncFindPlaceClient` wired to project params.

    Args:
        use_cache: Whether to attach a :class:`FindPlaceCache`.

    Returns:
        A configured :class:`AsyncFindPlaceClient`.
    """
    # Local import: keeps async/httpx-async optional at import time.
    from places_tools.places.async_find_place_client import (  # noqa: PLC0415
        AsyncFindPlaceClient,
    )

    api_cfg = get_places_api_params().to_config()
    return AsyncFindPlaceClient(
        api_key=api_cfg.api_key.get_secret_value(),
        cache=_build_find_cache() if use_cache else None,
        api_version=api_cfg.api_version,
    )


def make_async_place_details_client(
    *,
    use_cache: bool = True,
) -> AsyncPlaceDetailsClient:
    """Build an :class:`AsyncPlaceDetailsClient` wired to project params.

    Args:
        use_cache: Whether to attach a :class:`PlaceCache`.

    Returns:
        A configured :class:`AsyncPlaceDetailsClient`.
    """
    from places_tools.places.async_place_details_client import (  # noqa: PLC0415
        AsyncPlaceDetailsClient,
    )

    api_cfg = get_places_api_params().to_config()
    return AsyncPlaceDetailsClient(
        api_key=api_cfg.api_key.get_secret_value(),
        cache=_build_place_cache() if use_cache else None,
        api_version=api_cfg.api_version,
    )
