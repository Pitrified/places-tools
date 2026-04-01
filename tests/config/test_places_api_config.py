"""Tests for PlacesApiConfig."""

from pydantic import SecretStr

from places_tools.config.places_api_config import PlacesApiConfig


class TestPlacesApiConfig:
    """Tests for PlacesApiConfig."""

    def test_defaults(self) -> None:
        cfg = PlacesApiConfig(api_key=SecretStr("test-key"))
        assert cfg.api_version == "legacy"
        assert cfg.rate_limit_delay == 0.1

    def test_secret_masked(self) -> None:
        cfg = PlacesApiConfig(api_key=SecretStr("super-secret"))
        dumped = cfg.model_dump()
        assert dumped["api_key"] is not None
        assert "super-secret" not in str(cfg)
