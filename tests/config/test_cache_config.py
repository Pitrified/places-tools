"""Tests for CacheConfig."""

from pathlib import Path

from places_tools.config.cache_config import CacheConfig


class TestCacheConfig:
    """Tests for CacheConfig."""

    def test_defaults(self) -> None:
        cfg = CacheConfig(cache_fol=Path("/tmp/cache"))
        assert cfg.ttl_seconds is None

    def test_with_ttl(self) -> None:
        cfg = CacheConfig(cache_fol=Path("/tmp/cache"), ttl_seconds=3600)
        assert cfg.ttl_seconds == 3600
