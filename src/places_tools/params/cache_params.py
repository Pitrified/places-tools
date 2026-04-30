"""Cache params - loads actual values for the cache config.

Reads no environment variables. Values are derived from
``PlacesToolsPaths`` (for ``cache_fol``) and Python literals chosen per
deployment stage / location.

See Also:
    ``CacheConfig`` in ``src/places_tools/config/cache_config.py``
    ``docs/guides/params_config.md`` for the pattern guide.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from places_tools.config.cache_config import CacheConfig
from places_tools.params.env_type import EnvLocationType
from places_tools.params.env_type import EnvStageType
from places_tools.params.env_type import EnvType
from places_tools.params.env_type import UnknownEnvLocationError
from places_tools.params.env_type import UnknownEnvStageError

if TYPE_CHECKING:
    from pathlib import Path

    from places_tools.params.places_tools_paths import PlacesToolsPaths


class CacheParams:
    """Loads runtime values for the HTTP cache configuration.

    Args:
        env_type: Deployment environment. If ``None``, inferred from
            environment variables.
        paths: Optional ``PlacesToolsPaths`` instance providing the
            project's ``cache_fol``. If ``None``, a fresh
            ``PlacesToolsPaths`` is built for ``env_type``.
    """

    def __init__(
        self,
        env_type: EnvType | None = None,
        paths: PlacesToolsPaths | None = None,
    ) -> None:
        """Load cache params for the given environment."""
        self.env_type: EnvType = env_type or EnvType.from_env_var()
        if paths is None:
            # Local import to avoid a circular dependency at module load.
            from places_tools.params.places_tools_paths import (  # noqa: PLC0415
                PlacesToolsPaths,
            )

            paths = PlacesToolsPaths(env_type=self.env_type)
        self._paths = paths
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
        self.cache_fol: Path = self._paths.cache_fol / "places_api"
        self.ttl_seconds: int | None = None

    def _load_dev_params(self) -> None:
        # Dev: keep entries forever to avoid hammering the API.
        self.ttl_seconds = None
        match self.env_type.location:
            case EnvLocationType.LOCAL:
                pass
            case EnvLocationType.RENDER:
                pass
            case _:
                raise UnknownEnvLocationError(self.env_type.location)

    def _load_prod_params(self) -> None:
        # Prod: refresh after 30 days so place details do not go too stale.
        self.ttl_seconds = 30 * 24 * 3600
        match self.env_type.location:
            case EnvLocationType.LOCAL:
                pass
            case EnvLocationType.RENDER:
                pass
            case _:
                raise UnknownEnvLocationError(self.env_type.location)

    def to_config(self) -> CacheConfig:
        """Assemble and return the typed cache config."""
        return CacheConfig(
            cache_fol=self.cache_fol,
            ttl_seconds=self.ttl_seconds,
        )

    def __str__(self) -> str:
        """Return a human-readable summary."""
        s = "CacheParams:"
        s += f"\n  env_type: {self.env_type}"
        s += f"\n  cache_fol: {self.cache_fol}"
        s += f"\n  ttl_seconds: {self.ttl_seconds}"
        return s

    def __repr__(self) -> str:
        """Return the string representation."""
        return str(self)
