"""Tests for the Distance Matrix client."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from places_tools.geo.distance_matrix import DistanceMatrixClient
from places_tools.geo.distance_matrix import DistanceMatrixError
from places_tools.models.latlng import LatLng


def _resp(data: dict) -> MagicMock:
    r = MagicMock()
    r.status_code = 200
    r.json.return_value = data
    r.raise_for_status.return_value = None
    return r


def test_get_durations_ok() -> None:
    payload = {
        "status": "OK",
        "rows": [
            {
                "elements": [
                    {"status": "OK", "duration": {"value": 120}},
                    {"status": "ZERO_RESULTS"},
                ],
            },
        ],
    }
    http = MagicMock()
    http.get.return_value = _resp(payload)
    client = DistanceMatrixClient(api_key="k", http_client=http)
    out = client.get_durations(
        [LatLng(lat=0, lng=0)],
        [LatLng(lat=1, lng=1), LatLng(lat=2, lng=2)],
        mode="walking",
    )
    assert out == [[120, None]]


def test_get_distances_ok() -> None:
    payload = {
        "status": "OK",
        "rows": [
            {"elements": [{"status": "OK", "distance": {"value": 500}}]},
        ],
    }
    http = MagicMock()
    http.get.return_value = _resp(payload)
    client = DistanceMatrixClient(api_key="k", http_client=http)
    out = client.get_distances(
        [LatLng(lat=0, lng=0)],
        [LatLng(lat=1, lng=1)],
    )
    assert out == [[500]]


def test_top_level_error_raises() -> None:
    http = MagicMock()
    http.get.return_value = _resp({"status": "REQUEST_DENIED", "rows": []})
    client = DistanceMatrixClient(api_key="k", http_client=http)
    with pytest.raises(DistanceMatrixError, match="REQUEST_DENIED"):
        client.get_durations(
            [LatLng(lat=0, lng=0)],
            [LatLng(lat=1, lng=1)],
        )
