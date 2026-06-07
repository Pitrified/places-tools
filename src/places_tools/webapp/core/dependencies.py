"""Cached singletons for webapp services."""

from __future__ import annotations

from functools import lru_cache

from places_tools.params.places_tools_params import get_places_tools_paths
from places_tools.webapp.services.storage_service import StorageService


@lru_cache(maxsize=1)
def get_storage_service() -> StorageService:
    """Return the per-process StorageService instance."""
    paths = get_places_tools_paths()
    return StorageService(root=paths.webapp_data_fol)
