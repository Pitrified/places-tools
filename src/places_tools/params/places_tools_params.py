"""PlacesTools project params.

Parameters are actual value of the config.

The class is a singleton, so it can be accessed from anywhere in the code.

There is a parameter regarding the environment type (stage and location), which
is used to load different paths and other parameters based on the environment.
"""

from loguru import logger as lg

from places_tools.metaclasses.singleton import Singleton
from places_tools.params.cache_params import CacheParams
from places_tools.params.env_type import EnvType
from places_tools.params.places_api_params import PlacesApiParams
from places_tools.params.places_tools_paths import PlacesToolsPaths
from places_tools.params.sample_params import SampleParams
from places_tools.params.webapp_params import WebappParams


class PlacesToolsParams(metaclass=Singleton):
    """PlacesTools project parameters."""

    def __init__(self) -> None:
        """Load the PlacesTools params."""
        lg.info("Loading PlacesTools params")
        self.set_env_type()

    def set_env_type(self, env_type: EnvType | None = None) -> None:
        """Set the environment type.

        Args:
            env_type (EnvType | None): The environment type.
                If None, it will be set from the environment variables.
                Defaults to None.
        """
        if env_type is not None:
            self.env_type = env_type
        else:
            self.env_type = EnvType.from_env_var()
        self.load_config()

    def load_config(self) -> None:
        """Load the places_tools configuration."""
        self.paths = PlacesToolsPaths(env_type=self.env_type)
        self.sample = SampleParams()
        self.places_api = PlacesApiParams(env_type=self.env_type)
        self.cache = CacheParams(env_type=self.env_type, paths=self.paths)
        self.webapp = WebappParams(
            stage=self.env_type.stage,
            location=self.env_type.location,
        )

    def __str__(self) -> str:
        """Return the string representation of the object."""
        s = "PlacesToolsParams:"
        s += f"\n{self.paths}"
        s += f"\n{self.sample}"
        s += f"\n{self.places_api}"
        s += f"\n{self.cache}"
        s += f"\n{self.webapp}"
        return s

    def __repr__(self) -> str:
        """Return the string representation of the object."""
        return str(self)


def get_places_tools_params() -> PlacesToolsParams:
    """Get the places_tools params."""
    return PlacesToolsParams()


def get_places_tools_paths() -> PlacesToolsPaths:
    """Get the places_tools paths."""
    return get_places_tools_params().paths


def get_places_api_params() -> PlacesApiParams:
    """Get the places API params."""
    return get_places_tools_params().places_api


def get_cache_params() -> CacheParams:
    """Get the cache params."""
    return get_places_tools_params().cache


def get_webapp_params() -> WebappParams:
    """Get the webapp params."""
    return get_places_tools_params().webapp
