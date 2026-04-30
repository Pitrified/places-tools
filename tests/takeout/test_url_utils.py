"""Tests for ``extract_place_id_from_url``."""

from __future__ import annotations

import pytest

from places_tools.takeout.url_utils import extract_place_id_from_url


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        (None, None),
        ("", None),
        ("https://example.com", None),
        ("https://maps.google.com/?q=place_id:ChIJabc123", "ChIJabc123"),
        ("https://maps.google.com/?query_place_id=ChIJxyz", "ChIJxyz"),
        (
            "https://www.google.com/maps/place/Foo/data=!1sChIJpath456!2sX",
            "ChIJpath456",
        ),
    ],
)
def test_extract_place_id(url: str | None, expected: str | None) -> None:
    assert extract_place_id_from_url(url) == expected
