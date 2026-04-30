"""Tests for the async Places API clients."""

from __future__ import annotations

from unittest.mock import AsyncMock
from unittest.mock import MagicMock

import pytest

from places_tools.places.async_find_place_client import AsyncFindPlaceClient
from places_tools.places.async_place_details_client import AsyncPlaceDetailsClient
from places_tools.places.exceptions import PlaceDetailsError
from places_tools.places.exceptions import PlaceNotFoundError


def _async_resp(data: dict, status_code: int = 200) -> MagicMock:
    r = MagicMock()
    r.status_code = status_code
    r.json.return_value = data
    r.raise_for_status.return_value = None
    return r


@pytest.mark.asyncio
async def test_async_find_ok() -> None:
    http = MagicMock()
    http.get = AsyncMock(
        return_value=_async_resp(
            {
                "candidates": [{"place_id": "id1"}],
                "status": "OK",
            }
        ),
    )
    async with AsyncFindPlaceClient(api_key="k", http_client=http) as client:
        assert await client.find("X") == "id1"


@pytest.mark.asyncio
async def test_async_find_error() -> None:
    http = MagicMock()
    http.get = AsyncMock(
        return_value=_async_resp({"candidates": [], "status": "REQUEST_DENIED"}),
    )
    async with AsyncFindPlaceClient(api_key="k", http_client=http) as client:
        with pytest.raises(PlaceNotFoundError):
            await client.find("X")


@pytest.mark.asyncio
async def test_async_details_ok() -> None:
    http = MagicMock()
    http.get = AsyncMock(
        return_value=_async_resp(
            {
                "result": {"place_id": "p", "name": "P"},
                "status": "OK",
            }
        ),
    )
    async with AsyncPlaceDetailsClient(api_key="k", http_client=http) as client:
        place = await client.get("p")
    assert place.place_id == "p"


@pytest.mark.asyncio
async def test_async_details_error() -> None:
    http = MagicMock()
    http.get = AsyncMock(
        return_value=_async_resp({"result": {}, "status": "INVALID_REQUEST"}),
    )
    async with AsyncPlaceDetailsClient(api_key="k", http_client=http) as client:
        with pytest.raises(PlaceDetailsError):
            await client.get("p")
