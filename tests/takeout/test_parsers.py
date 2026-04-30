"""Tests for the Takeout parsers (CSV + GeoJSON)."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest

from places_tools.takeout.csv_parser import parse_csv
from places_tools.takeout.geojson_parser import parse_geojson
from places_tools.takeout.parse_takeout import UnsupportedTakeoutFormatError
from places_tools.takeout.parse_takeout import parse_takeout

if TYPE_CHECKING:
    from pathlib import Path

# ---------- CSV ----------


def _write(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def test_csv_english_headers(tmp_path: Path) -> None:
    p = tmp_path / "Favourites.csv"
    _write(
        p,
        "Title,Note,URL,Comment\n"
        "Cafe A,nice,https://maps.google.com/?q=place_id:ChIJaaa,extra\n"
        "Cafe B,,https://example.com,\n",
    )
    sl = parse_csv(p)
    assert sl.name == "Favourites"
    assert len(sl.places) == 2
    assert sl.places[0].name == "Cafe A"
    assert sl.places[0].place_id == "ChIJaaa"
    assert sl.places[0].note == "nice"
    assert sl.places[0].list_name == "Favourites"
    assert sl.places[1].place_id is None


def test_csv_italian_headers(tmp_path: Path) -> None:
    p = tmp_path / "Da visitare.csv"
    _write(
        p,
        "Titolo,Nota,URL,Commento\n"
        "Bar Centrale,buono,https://maps.google.com/?q=Bar,\n",
    )
    sl = parse_csv(p)
    assert sl.places[0].name == "Bar Centrale"
    assert sl.places[0].note == "buono"


def test_csv_missing_optional_columns(tmp_path: Path) -> None:
    p = tmp_path / "Min.csv"
    _write(p, "Title\nOnly Name\n")
    sl = parse_csv(p)
    assert len(sl.places) == 1
    assert sl.places[0].name == "Only Name"
    assert sl.places[0].url is None
    assert sl.places[0].note is None


def test_csv_empty_file(tmp_path: Path) -> None:
    p = tmp_path / "Empty.csv"
    p.touch()
    sl = parse_csv(p)
    assert sl.places == []


def test_csv_with_bom(tmp_path: Path) -> None:
    p = tmp_path / "BOM.csv"
    p.write_text("\ufeffTitle,URL\nA,https://e.com\n", encoding="utf-8")
    sl = parse_csv(p)
    assert sl.places[0].name == "A"


def test_csv_saved_at_iso8601(tmp_path: Path) -> None:
    p = tmp_path / "Times.csv"
    _write(
        p,
        "Title,URL,Created\nPlace,https://maps.google.com/,2024-01-15T12:30:00Z\n",
    )
    sl = parse_csv(p)
    assert sl.places[0].saved_at is not None
    assert sl.places[0].saved_at.year == 2024


def test_csv_skips_unnamed_rows(tmp_path: Path) -> None:
    p = tmp_path / "Skip.csv"
    _write(p, "Title,URL\n,https://x.com\nGood,https://y.com\n")
    sl = parse_csv(p)
    assert len(sl.places) == 1
    assert sl.places[0].name == "Good"


# ---------- GeoJSON ----------


def test_geojson_basic(tmp_path: Path) -> None:
    p = tmp_path / "Saved Places.json"
    payload = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [-0.1278, 51.5074],
                },
                "properties": {
                    "name": "Big Ben",
                    "google_maps_url": (
                        "https://www.google.com/maps/place/X/!1sChIJbigben"
                    ),
                },
            },
        ],
    }
    p.write_text(json.dumps(payload), encoding="utf-8")
    sl = parse_geojson(p)
    assert len(sl.places) == 1
    place = sl.places[0]
    assert place.name == "Big Ben"
    assert place.location is not None
    assert place.location.lng == -0.1278
    assert place.location.lat == 51.5074
    assert place.place_id == "ChIJbigben"


def test_geojson_skips_unnamed(tmp_path: Path) -> None:
    p = tmp_path / "X.json"
    payload = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [0, 0]},
                "properties": {},
            },
        ],
    }
    p.write_text(json.dumps(payload), encoding="utf-8")
    sl = parse_geojson(p)
    assert sl.places == []


def test_geojson_empty_collection(tmp_path: Path) -> None:
    p = tmp_path / "X.geojson"
    p.write_text(
        json.dumps({"type": "FeatureCollection", "features": []}),
        encoding="utf-8",
    )
    sl = parse_geojson(p)
    assert sl.places == []


# ---------- parse_takeout dispatch ----------


def test_parse_takeout_csv(tmp_path: Path) -> None:
    p = tmp_path / "x.csv"
    _write(p, "Title\nA\n")
    sl = parse_takeout(p)
    assert sl.places[0].name == "A"


def test_parse_takeout_geojson(tmp_path: Path) -> None:
    p = tmp_path / "x.geojson"
    p.write_text(
        json.dumps(
            {
                "type": "FeatureCollection",
                "features": [
                    {
                        "type": "Feature",
                        "geometry": {"type": "Point", "coordinates": [1, 2]},
                        "properties": {"name": "Z"},
                    },
                ],
            }
        ),
        encoding="utf-8",
    )
    sl = parse_takeout(p)
    assert sl.places[0].name == "Z"


def test_parse_takeout_unsupported(tmp_path: Path) -> None:
    p = tmp_path / "x.txt"
    p.touch()
    with pytest.raises(UnsupportedTakeoutFormatError):
        parse_takeout(p)
