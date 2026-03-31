"""Test the places_tools paths."""

from places_tools.params.places_tools_params import get_places_tools_paths


def test_places_tools_paths() -> None:
    """Test the places_tools paths."""
    places_tools_paths = get_places_tools_paths()
    assert places_tools_paths.src_fol.name == "places_tools"
    assert places_tools_paths.root_fol.name == "places-tools"
    assert places_tools_paths.data_fol.name == "data"
