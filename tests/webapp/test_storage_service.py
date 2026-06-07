"""Tests for the JSON StorageService."""

from __future__ import annotations

from pathlib import Path

import pytest

from places_tools.models.latlng import LatLng
from places_tools.models.place import Place
from places_tools.models.saved_list import SavedList
from places_tools.models.saved_place import SavedPlace
from places_tools.webapp.services.storage_service import ListNotFoundError
from places_tools.webapp.services.storage_service import PlaceNotFoundError
from places_tools.webapp.services.storage_service import StorageService


@pytest.fixture
def storage(tmp_path: Path) -> StorageService:
    """Return a StorageService rooted in an isolated tmp folder."""
    return StorageService(root=tmp_path)


def test_save_and_load_list_roundtrip(storage: StorageService) -> None:
    saved_list = SavedList(
        name="Want to go",
        places=[
            SavedPlace(
                name="Cafe A",
                place_id="ABC",
                location=LatLng(lat=45.0, lng=9.0),
            ),
            SavedPlace(name="Bar B"),
        ],
    )
    meta = storage.save_list(saved_list)

    assert meta.name == "Want to go"
    assert meta.place_count == 2

    loaded = storage.load_list(meta.list_id)
    assert loaded.name == "Want to go"
    assert [p.name for p in loaded.places] == ["Cafe A", "Bar B"]

    metas = storage.list_all()
    assert any(m.list_id == meta.list_id for m in metas)


def test_load_missing_list_raises(storage: StorageService) -> None:
    with pytest.raises(ListNotFoundError):
        storage.load_list("does-not-exist")


def test_place_roundtrip(storage: StorageService) -> None:
    place = Place(
        place_id="XYZ",
        name="Test place",
        location=LatLng(lat=10.0, lng=20.0),
    )
    storage.save_place(place)
    assert storage.has_place("XYZ")

    loaded = storage.load_place("XYZ")
    assert loaded.name == "Test place"
    assert loaded.location is not None
    assert loaded.location.lat == 10.0


def test_load_missing_place_raises(storage: StorageService) -> None:
    with pytest.raises(PlaceNotFoundError):
        storage.load_place("nope")


def test_delete_list_is_idempotent(storage: StorageService) -> None:
    storage.delete_list("missing")  # no error
    saved = SavedList(name="L", places=[])
    meta = storage.save_list(saved)
    storage.delete_list(meta.list_id)
    with pytest.raises(ListNotFoundError):
        storage.load_list(meta.list_id)
