"""Tests for Places API clients."""

from unittest.mock import MagicMock

import pytest

from places_tools.cache.place_caches import FindPlaceCache
from places_tools.cache.place_caches import PlaceCache
from places_tools.places.exceptions import PlaceDetailsError
from places_tools.places.exceptions import PlaceNotFoundError
from places_tools.places.find_place_client import FindPlaceClient
from places_tools.places.place_details_client import PlaceDetailsClient
from places_tools.places.place_field import PlaceField


class _FakeResponse:
    """Minimal fake for httpx.Response."""

    def __init__(self, data: dict, status_code: int = 200) -> None:
        self._data = data
        self.status_code = status_code

    def json(self) -> dict:
        return self._data

    def raise_for_status(self) -> None:
        if self.status_code >= 400:  # pragma: no cover
            msg = f"HTTP {self.status_code}"
            raise RuntimeError(msg)


def _mock_http_get(response: _FakeResponse) -> MagicMock:
    """Build a mock httpx.Client with ``.get`` returning ``response``."""
    http = MagicMock()
    http.get.return_value = response
    return http


def _mock_http_post(response: _FakeResponse) -> MagicMock:
    """Build a mock httpx.Client with ``.post`` returning ``response``."""
    http = MagicMock()
    http.post.return_value = response
    return http


class TestFindPlaceClient:
    """Tests for FindPlaceClient."""

    def test_find_ok(self) -> None:
        resp = _FakeResponse(
            {
                "candidates": [{"place_id": "ChIJabc123"}],
                "status": "OK",
            }
        )
        client = FindPlaceClient(
            api_key="fake-key",
            http_client=_mock_http_get(resp),
        )
        assert client.find("Bordelaise London") == "ChIJabc123"

    def test_find_zero_results(self) -> None:
        resp = _FakeResponse({"candidates": [], "status": "ZERO_RESULTS"})
        client = FindPlaceClient(
            api_key="fake-key",
            http_client=_mock_http_get(resp),
        )
        assert client.find("Nonexistent Place") is None

    def test_find_error_status(self) -> None:
        resp = _FakeResponse({"candidates": [], "status": "REQUEST_DENIED"})
        client = FindPlaceClient(
            api_key="fake-key",
            http_client=_mock_http_get(resp),
        )
        with pytest.raises(PlaceNotFoundError, match="REQUEST_DENIED"):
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
            http_client=MagicMock(),
        )
        assert client.find("Bordelaise") == "cached_id"

    def test_find_passes_raw_query(self) -> None:
        """The query must be passed unencoded to httpx (no double-encoding)."""
        resp = _FakeResponse(
            {
                "candidates": [{"place_id": "id"}],
                "status": "OK",
            }
        )
        http = _mock_http_get(resp)
        client = FindPlaceClient(api_key="key", http_client=http)
        client.find("Caf\u00e9 & Bar")
        # Inspect the params passed to httpx.get.
        _, kwargs = http.get.call_args
        assert kwargs["params"]["input"] == "Caf\u00e9 & Bar"

    def test_find_new_api(self) -> None:
        resp = _FakeResponse(
            {
                "places": [{"id": "new_id", "displayName": {"text": "X"}}],
            }
        )
        client = FindPlaceClient(
            api_key="fake-key",
            api_version="new",
            http_client=_mock_http_post(resp),
        )
        assert client.find("X") == "new_id"


class TestPlaceDetailsClient:
    """Tests for PlaceDetailsClient."""

    def test_get_ok(self) -> None:
        resp = _FakeResponse(
            {
                "result": {
                    "place_id": "ChIJabc123",
                    "name": "Test Place",
                    "formatted_address": "123 Main St",
                    "geometry": {"location": {"lat": 51.5, "lng": -0.1}},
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
                        "weekday_text": ["Monday: 9:00 AM - 5:00 PM"],
                    },
                    "editorial_summary": {"overview": "Great food"},
                    "photos": [{"photo_reference": "ref1"}],
                },
                "status": "OK",
            }
        )
        client = PlaceDetailsClient(
            api_key="fake-key",
            http_client=_mock_http_get(resp),
        )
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
        resp = _FakeResponse({"result": {}, "status": "INVALID_REQUEST"})
        client = PlaceDetailsClient(
            api_key="fake-key",
            http_client=_mock_http_get(resp),
        )
        with pytest.raises(PlaceDetailsError, match="INVALID_REQUEST"):
            client.get("bad_id")

    def test_get_uses_cache(self, tmp_path) -> None:
        cache = PlaceCache(cache_fol=tmp_path / "cache")
        fields = frozenset(f.value for f in {PlaceField.NAME, PlaceField.PLACE_ID})
        cached_data = {
            "result": {"place_id": "abc", "name": "Cached"},
            "status": "OK",
        }
        cache.set("abc", cached_data, fields=fields)
        client = PlaceDetailsClient(
            api_key="fake-key",
            cache=cache,
            http_client=MagicMock(),
        )
        place = client.get(
            "abc",
            fields=frozenset({PlaceField.NAME, PlaceField.PLACE_ID}),
        )
        assert place.name == "Cached"

    def test_get_minimal_result(self) -> None:
        resp = _FakeResponse(
            {
                "result": {"place_id": "min", "name": "Minimal"},
                "status": "OK",
            }
        )
        client = PlaceDetailsClient(
            api_key="fake-key",
            http_client=_mock_http_get(resp),
        )
        place = client.get("min")
        assert place.place_id == "min"
        assert place.location is None
        assert place.address_components is None

    def test_get_new_api(self) -> None:
        resp = _FakeResponse(
            {
                "id": "new_id",
                "displayName": {"text": "Hello"},
                "formattedAddress": "1 Test Way",
                "location": {"latitude": 1.0, "longitude": 2.0},
                "rating": 4.2,
            }
        )
        client = PlaceDetailsClient(
            api_key="fake-key",
            api_version="new",
            http_client=_mock_http_get(resp),
        )
        place = client.get("new_id")
        assert place.place_id == "new_id"
        assert place.name == "Hello"
        assert place.formatted_address == "1 Test Way"
        assert place.location is not None
        assert place.location.lat == 1.0
        assert place.rating == 4.2

    def test_retry_transport_default(self) -> None:
        """Default sync client comes with a configured timeout."""
        client = PlaceDetailsClient(api_key="fake-key")
        assert client._http.timeout is not None  # noqa: SLF001
        client.close()
