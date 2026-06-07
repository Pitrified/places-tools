"""Tests for the SearchService."""

from __future__ import annotations

from pathlib import Path

import pytest

from places_tools.geo.bbox import BoundingBox
from places_tools.models.latlng import LatLng
from places_tools.models.saved_list import SavedList
from places_tools.models.saved_place import SavedPlace
from places_tools.webapp.services.search_service import GeoFilter
from places_tools.webapp.services.search_service import SearchService
from places_tools.webapp.services.storage_service import StorageService


@pytest.fixture
def populated(tmp_path: Path) -> StorageService:
    """Storage prefilled with three places."""
    storage = StorageService(root=tmp_path)
    duomo = LatLng(lat=45.4642, lng=9.1900)
    castle = LatLng(lat=45.4707, lng=9.1795)
    storage.save_list(
        SavedList(
            name="Milan",
            places=[
                SavedPlace(name="Duomo", place_id="D", location=duomo),
                SavedPlace(name="Sforza Castle", place_id="S", location=castle),
                SavedPlace(
                    name="Far away",
                    place_id="F",
                    location=LatLng(lat=0.0, lng=0.0),
                ),
            ],
        ),
    )
    return storage


def test_keyword_filter(populated: StorageService) -> None:
    svc = SearchService(storage=populated)
    hits = svc.search(query="duomo")
    assert len(hits) == 1
    assert hits[0].name == "Duomo"


def test_bbox_filter(populated: StorageService) -> None:
    svc = SearchService(storage=populated)
    bbox = BoundingBox(
        sw=LatLng(lat=45.0, lng=9.0),
        ne=LatLng(lat=46.0, lng=10.0),
    )
    hits = svc.search(geo=GeoFilter(bbox=bbox))
    names = {h.name for h in hits}
    assert names == {"Duomo", "Sforza Castle"}


def test_near_radius_sorts_by_distance(populated: StorageService) -> None:
    svc = SearchService(storage=populated)
    near = LatLng(lat=45.4642, lng=9.1900)
    hits = svc.search(geo=GeoFilter(near=near, radius_km=5))
    assert hits[0].name == "Duomo"
    assert all(h.distance_km is not None and h.distance_km <= 5 for h in hits)
