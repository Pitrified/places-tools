"""Places API params - loads actual values for the Places API config.

See Also:
    ``PlacesApiConfig`` in ``src/places_tools/config/places_api_config.py``
    ``docs/guides/params_config.md`` for the pattern guide.
"""

import os
from typing import Literal

from pydantic import SecretStr

from places_tools.config.places_api_config import PlacesApiConfig
from places_tools.params.env_type import EnvLocationType
from places_tools.params.env_type import EnvStageType
from places_tools.params.env_type import EnvType
from places_tools.params.env_type import UnknownEnvLocationError
from places_tools.params.env_type import UnknownEnvStageError


def _load_api_key() -> SecretStr:
    """Load the Google Maps API key from the environment.

    Raises:
        KeyError: If ``GOOGLE_MAPS_API_KEY`` is not set.
    """
    return SecretStr(os.environ["GOOGLE_MAPS_API_KEY"])


class PlacesApiParams:
    """Loads runtime values for the Google Places API configuration.

    Args:
        env_type: Deployment environment. If ``None``, inferred from
            environment variables.
    """

    def __init__(self, env_type: EnvType | None = None) -> None:
        """Load Places API params for the given environment."""
        self.env_type: EnvType = env_type or EnvType.from_env_var()
        self._load_params()

    def _load_params(self) -> None:
        self._load_common_params()
        match self.env_type.stage:
            case EnvStageType.DEV:
                self._load_dev_params()
            case EnvStageType.PROD:
                self._load_prod_params()
            case _:
                raise UnknownEnvStageError(self.env_type.stage)

    def _load_common_params(self) -> None:
        self.api_key: SecretStr = _load_api_key()
        self.api_version: str = "legacy"
        self.rate_limit_delay: float = 0.1

    def _load_dev_params(self) -> None:
        match self.env_type.location:
            case EnvLocationType.LOCAL:
                pass
            case EnvLocationType.RENDER:
                pass
            case _:
                raise UnknownEnvLocationError(self.env_type.location)

    def _load_prod_params(self) -> None:
        match self.env_type.location:
            case EnvLocationType.LOCAL:
                pass
            case EnvLocationType.RENDER:
                pass
            case _:
                raise UnknownEnvLocationError(self.env_type.location)

    def to_config(self) -> PlacesApiConfig:
        """Assemble and return the typed config model."""
        api_version: Literal["legacy", "new"] = self.api_version  # type: ignore[assignment]
        return PlacesApiConfig(
            api_key=self.api_key,
            api_version=api_version,
            rate_limit_delay=self.rate_limit_delay,
        )

    def __str__(self) -> str:
        """Return a human-readable summary with secrets masked."""
        s = "PlacesApiParams:"
        s += f"\n  env_type: {self.env_type}"
        s += "\n  api_key: [REDACTED]"
        s += f"\n  api_version: {self.api_version}"
        s += f"\n  rate_limit_delay: {self.rate_limit_delay}"
        return s

    def __repr__(self) -> str:
        """Return the string representation."""
        return str(self)
