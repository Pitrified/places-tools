"""Tests for Places API clients."""

from unittest.mock import patch

import pytest

from places_tools.cache.place_caches import FindPlaceCache
from places_tools.cache.place_caches import PlaceCache
from places_tools.places.exceptions import PlaceDetailsError
from places_tools.places.exceptions import PlaceNotFoundError
from places_tools.places.find_place_client import FindPlaceClient
from places_tools.places.place_details_client import PlaceDetailsClient
from places_tools.places.place_field import PlaceField

_FIND = "places_tools.places.find_place_client.httpx.get"
_DETAILS = "places_tools.places.place_details_client.httpx.get"


class _FakeResponse:
    """Minimal fake for httpx.Response."""

    def __init__(self, data: dict) -> None:
        self._data = data
        self.status_code = 200

    def json(self) -> dict:
        return self._data

    def raise_for_status(self) -> None:
        pass


class TestFindPlaceClient:
    """Tests for FindPlaceClient."""

    def test_find_ok(self) -> None:
        resp_data = {
            "candidates": [{"place_id": "ChIJabc123"}],
            "status": "OK",
        }
        fake = _FakeResponse(resp_data)
        with patch(_FIND, return_value=fake):
            client = FindPlaceClient(api_key="fake-key")
            result = client.find("Bordelaise London")
        assert result == "ChIJabc123"

    def test_find_zero_results(self) -> None:
        resp_data = {
            "candidates": [],
            "status": "ZERO_RESULTS",
        }
        fake = _FakeResponse(resp_data)
        with patch(_FIND, return_value=fake):
            client = FindPlaceClient(api_key="fake-key")
            result = client.find("Nonexistent Place")
        assert result is None

    def test_find_error_status(self) -> None:
        resp_data = {
            "candidates": [],
            "status": "REQUEST_DENIED",
        }
        fake = _FakeResponse(resp_data)
        with patch(_FIND, return_value=fake):
            client = FindPlaceClient(api_key="fake-key")
            with pytest.raises(
                PlaceNotFoundError,
                match="REQUEST_DENIED",
            ):
                client.find("Test")

    def test_find_uses_cache(self, tmp_path) -> None:
        cache = FindPlaceCache(cache_fol=tmp_path / "cache")
        cache.set(
            "Bordelaise",
            {
                "candidates": [{"place_id": "cached_id"}],
                "status": "OK",
            },
        )
        client = FindPlaceClient(
            api_key="fake-key",
            cache=cache,
        )
        result = client.find("Bordelaise")
        assert result == "cached_id"


class TestPlaceDetailsClient:
    """Tests for PlaceDetailsClient."""

    def test_get_ok(self) -> None:
        resp_data = {
            "result": {
                "place_id": "ChIJabc123",
                "name": "Test Place",
                "formatted_address": "123 Main St",
                "geometry": {
                    "location": {"lat": 51.5, "lng": -0.1},
                },
                "types": ["restaurant"],
                "rating": 4.5,
                "user_ratings_total": 200,
                "address_components": [
                    {
                        "long_name": "London",
                        "short_name": "London",
                        "types": ["locality"],
                    },
                ],
                "opening_hours": {
                    "open_now": True,
                    "weekday_text": [
                        "Monday: 9:00 AM - 5:00 PM",
                    ],
                },
                "editorial_summary": {
                    "overview": "Great food",
                },
                "photos": [{"photo_reference": "ref1"}],
            },
            "status": "OK",
        }
        fake = _FakeResponse(resp_data)
        with patch(_DETAILS, return_value=fake):
            client = PlaceDetailsClient(api_key="fake-key")
            place = client.get("ChIJabc123")
        assert place.place_id == "ChIJabc123"
        assert place.name == "Test Place"
        assert place.location is not None
        assert place.location.lat == 51.5
        assert place.rating == 4.5
        assert place.address_components is not None
        assert len(place.address_components) == 1
        assert place.opening_hours is not None
        assert place.opening_hours.open_now is True
        assert place.editorial_summary == "Great food"
        assert place.photos == ["ref1"]

    def test_get_error_status(self) -> None:
        resp_data = {
            "result": {},
            "status": "INVALID_REQUEST",
        }
        fake = _FakeResponse(resp_data)
        with patch(_DETAILS, return_value=fake):
            client = PlaceDetailsClient(api_key="fake-key")
            with pytest.raises(
                PlaceDetailsError,
                match="INVALID_REQUEST",
            ):
                client.get("bad_id")

    def test_get_uses_cache(self, tmp_path) -> None:
        cache = PlaceCache(cache_fol=tmp_path / "cache")
        fields = frozenset(f.value for f in {PlaceField.NAME, PlaceField.PLACE_ID})
        cached_data = {
            "result": {
                "place_id": "abc",
                "name": "Cached",
            },
            "status": "OK",
        }
        cache.set("abc", cached_data, fields=fields)
        client = PlaceDetailsClient(
            api_key="fake-key",
            cache=cache,
        )
        place = client.get(
            "abc",
            fields=frozenset(
                {PlaceField.NAME, PlaceField.PLACE_ID},
            ),
        )
        assert place.name == "Cached"

    def test_get_minimal_result(self) -> None:
        resp_data = {
            "result": {
                "place_id": "min",
                "name": "Minimal",
            },
            "status": "OK",
        }
        fake = _FakeResponse(resp_data)
        with patch(_DETAILS, return_value=fake):
            client = PlaceDetailsClient(api_key="fake-key")
            place = client.get("min")
        assert place.place_id == "min"
        assert place.location is None
        assert place.address_components is None
