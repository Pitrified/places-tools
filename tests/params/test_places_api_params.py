"""Tests for PlacesApiParams."""

from places_tools.params.env_type import EnvLocationType
from places_tools.params.env_type import EnvStageType
from places_tools.params.env_type import EnvType
from places_tools.params.places_api_params import PlacesApiParams


class TestPlacesApiParams:
    """Tests for PlacesApiParams."""

    def test_loads_api_key(self) -> None:
        env = EnvType(stage=EnvStageType.DEV, location=EnvLocationType.LOCAL)
        params = PlacesApiParams(env_type=env)
        cfg = params.to_config()
        assert cfg.api_key.get_secret_value() == "test-maps-key-do-not-use-in-prod"

    def test_str_masks_secret(self) -> None:
        env = EnvType(stage=EnvStageType.DEV, location=EnvLocationType.LOCAL)
        params = PlacesApiParams(env_type=env)
        text = str(params)
        assert "[REDACTED]" in text
        assert "test-maps-key" not in text

    def test_default_values(self) -> None:
        env = EnvType(stage=EnvStageType.DEV, location=EnvLocationType.LOCAL)
        params = PlacesApiParams(env_type=env)
        cfg = params.to_config()
        assert cfg.api_version == "legacy"
        assert cfg.rate_limit_delay == 0.1
