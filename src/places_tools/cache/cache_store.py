"""Generic JSON file cache with optional TTL.

Provides a ``CacheStore[T]`` that stores and retrieves JSON-serializable
values under a configurable folder. Cache keys are semantic strings
(not raw URL hashes) so entries are human-readable and debuggable.
"""

from __future__ import annotations

import json
from pathlib import Path
import time
from typing import Generic
from typing import TypeVar

from loguru import logger as lg

T = TypeVar("T")


class CacheStore(Generic[T]):
    """File-backed JSON cache with optional TTL.

    Each entry is stored as a ``.json`` file named after its key (with
    unsafe characters replaced). Supports ``get``, ``set``, and
    ``invalidate`` operations.

    Attributes:
        cache_fol:
            Root folder where cache files are stored.
        ttl_seconds:
            Time-to-live in seconds. ``None`` means entries never expire.
    """

    def __init__(
        self,
        cache_fol: Path,
        ttl_seconds: int | None = None,
    ) -> None:
        self.cache_fol = cache_fol
        self.ttl_seconds = ttl_seconds
        self.cache_fol.mkdir(parents=True, exist_ok=True)

    def _key_to_path(self, key: str) -> Path:
        """Convert a semantic key to a cache file path."""
        safe_key = key.replace("/", "_").replace(":", "_").replace(" ", "_")
        return self.cache_fol / f"{safe_key}.json"

    def get(self, key: str) -> T | None:
        """Retrieve a cached value by key.

        Returns ``None`` if the key is not found or the entry has expired.

        Args:
            key: Semantic cache key.
        """
        path = self._key_to_path(key)
        if not path.exists():
            return None

        wrapper = json.loads(path.read_text(encoding="utf-8"))

        if self.ttl_seconds is not None:
            stored_at = wrapper.get("stored_at", 0)
            if time.time() - stored_at > self.ttl_seconds:
                lg.debug(f"Cache expired for key: {key}")
                path.unlink(missing_ok=True)
                return None

        return wrapper.get("data")

    def set(self, key: str, value: T) -> None:
        """Store a value under the given key.

        Args:
            key: Semantic cache key.
            value: JSON-serializable value to store.
        """
        path = self._key_to_path(key)
        wrapper = {
            "stored_at": time.time(),
            "data": value,
        }
        path.write_text(
            json.dumps(wrapper, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        lg.debug(f"Cached value for key: {key}")

    def invalidate(self, key: str) -> bool:
        """Remove a cached entry.

        Args:
            key: Semantic cache key.

        Returns:
            ``True`` if the entry was removed, ``False`` if it did not exist.
        """
        path = self._key_to_path(key)
        if path.exists():
            path.unlink()
            return True
        return False
