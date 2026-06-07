"""Typed cache wrappers for Places API responses."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from places_tools.cache.cache_store import CacheStore


class FindPlaceCache:
    """Cache for Find Place API responses.

    Keys are the query strings; values are the raw API response dicts.
    """

    def __init__(self, cache_fol: Path, ttl_seconds: int | None = None) -> None:
        self._store: CacheStore[dict[str, Any]] = CacheStore(
            cache_fol=cache_fol / "find_place",
            ttl_seconds=ttl_seconds,
        )

    def get(self, query: str) -> dict[str, Any] | None:
        """Retrieve a cached Find Place response."""
        return self._store.get(query)

    def set(self, query: str, data: dict[str, Any]) -> None:
        """Cache a Find Place response."""
        self._store.set(query, data)


class PlaceCache:
    """Cache for Place Details API responses.

    Keys are built from ``place_id`` and sorted field set for
    deterministic lookups.
    """

    def __init__(self, cache_fol: Path, ttl_seconds: int | None = None) -> None:
        self._store: CacheStore[dict[str, Any]] = CacheStore(
            cache_fol=cache_fol / "place_details",
            ttl_seconds=ttl_seconds,
        )

    @staticmethod
    def _build_key(place_id: str, fields: frozenset[str] | None = None) -> str:
        """Build a deterministic cache key from place_id and fields."""
        if fields:
            fields_str = ",".join(sorted(fields))
            return f"{place_id}__{fields_str}"
        return place_id

    def get(
        self,
        place_id: str,
        fields: frozenset[str] | None = None,
    ) -> dict[str, Any] | None:
        """Retrieve a cached Place Details response."""
        key = self._build_key(place_id, fields)
        return self._store.get(key)

    def set(
        self,
        place_id: str,
        data: dict[str, Any],
        fields: frozenset[str] | None = None,
    ) -> None:
        """Cache a Place Details response."""
        key = self._build_key(place_id, fields)
        self._store.set(key, data)
