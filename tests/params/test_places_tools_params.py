"""Test the PlacesToolsParams class."""

from places_tools.params.places_tools_params import PlacesToolsParams
from places_tools.params.places_tools_params import get_places_tools_params
from places_tools.params.places_tools_paths import PlacesToolsPaths
from places_tools.params.sample_params import SampleParams


def test_places_tools_params_singleton() -> None:
    """Test that PlacesToolsParams is a singleton."""
    params1 = PlacesToolsParams()
    params2 = PlacesToolsParams()
    assert params1 is params2
    assert get_places_tools_params() is params1


def test_places_tools_params_init() -> None:
    """Test initialization of PlacesToolsParams."""
    params = PlacesToolsParams()
    assert isinstance(params.paths, PlacesToolsPaths)
    assert isinstance(params.sample, SampleParams)


def test_places_tools_params_str() -> None:
    """Test string representation."""
    params = PlacesToolsParams()
    s = str(params)
    assert "PlacesToolsParams:" in s
    assert "PlacesToolsPaths:" in s
    assert "SampleParams:" in s
