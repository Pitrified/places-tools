"""Tests for Google Takeout parsers."""

import json
from pathlib import Path

import pytest

from places_tools.takeout.csv_parser import parse_csv
from places_tools.takeout.geojson_parser import parse_geojson
from places_tools.takeout.parse_takeout import UnsupportedTakeoutFormatError
from places_tools.takeout.parse_takeout import parse_takeout


@pytest.fixture
def csv_english(tmp_path: Path) -> Path:
    """Create a sample English CSV file."""
    fp = tmp_path / "Want to go.csv"
    fp.write_text(
        "Title,Note,URL,Comment\n"
        "Bordelaise,,https://maps.google.com/?cid=123,Great wine\n"
        "NO.79 Coffee,Try the mousse,https://maps.google.com/?cid=456,\n",
        encoding="utf-8",
    )
    return fp


@pytest.fixture
def csv_italian(tmp_path: Path) -> Path:
    """Create a sample Italian CSV file."""
    fp = tmp_path / "Da visitare.csv"
    fp.write_text(
        "Titolo,Nota,URL,Commento\n"
        "Trattoria da Mario,,https://maps.google.com/?cid=789,Ottimo\n",
        encoding="utf-8",
    )
    return fp


@pytest.fixture
def csv_empty(tmp_path: Path) -> Path:
    """Create an empty CSV file."""
    fp = tmp_path / "empty.csv"
    fp.write_text("", encoding="utf-8")
    return fp


@pytest.fixture
def csv_no_recognized_headers(tmp_path: Path) -> Path:
    """Create a CSV with unrecognized headers."""
    fp = tmp_path / "bad.csv"
    fp.write_text("Foo,Bar,Baz\na,b,c\n", encoding="utf-8")
    return fp


@pytest.fixture
def geojson_file(tmp_path: Path) -> Path:
    """Create a sample GeoJSON file."""
    data = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [-0.1278, 51.5074],
                },
                "properties": {
                    "name": "Bordelaise",
                    "google_maps_url": "https://maps.google.com/?cid=123",
                },
            },
            {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [-0.135, 51.513],
                },
                "properties": {
                    "Title": "Soho Cafe",
                    "Google Maps URL": "https://maps.google.com/?cid=456",
                },
            },
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": []},
                "properties": {"name": "No coords place"},
            },
        ],
    }
    fp = tmp_path / "Saved Places.json"
    fp.write_text(json.dumps(data), encoding="utf-8")
    return fp


@pytest.fixture
def geojson_empty(tmp_path: Path) -> Path:
    """Create an empty GeoJSON file."""
    fp = tmp_path / "empty.json"
    fp.write_text(json.dumps({"type": "FeatureCollection", "features": []}))
    return fp


class TestCsvParser:
    """Tests for CSV parsing."""

    def test_english_csv(self, csv_english: Path) -> None:
        result = parse_csv(csv_english)
        assert result.name == "Want to go"
        assert len(result.places) == 2
        assert result.places[0].name == "Bordelaise"
        assert result.places[0].note == "Great wine"
        assert result.places[0].url == "https://maps.google.com/?cid=123"
        assert result.places[0].list_name == "Want to go"

    def test_italian_csv(self, csv_italian: Path) -> None:
        result = parse_csv(csv_italian)
        assert len(result.places) == 1
        assert result.places[0].name == "Trattoria da Mario"
        assert result.places[0].note == "Ottimo"

    def test_custom_list_name(self, csv_english: Path) -> None:
        result = parse_csv(csv_english, list_name="My Custom List")
        assert result.name == "My Custom List"

    def test_empty_csv(self, csv_empty: Path) -> None:
        result = parse_csv(csv_empty)
        assert len(result.places) == 0

    def test_no_recognized_headers(self, csv_no_recognized_headers: Path) -> None:
        result = parse_csv(csv_no_recognized_headers)
        assert len(result.places) == 0


class TestGeoJsonParser:
    """Tests for GeoJSON parsing."""

    def test_parses_features(self, geojson_file: Path) -> None:
        result = parse_geojson(geojson_file)
        assert result.name == "Saved Places"
        assert len(result.places) == 3

    def test_coordinates(self, geojson_file: Path) -> None:
        result = parse_geojson(geojson_file)
        bordelaise = result.places[0]
        assert bordelaise.location is not None
        assert bordelaise.location.lat == pytest.approx(51.5074)
        assert bordelaise.location.lng == pytest.approx(-0.1278)

    def test_alternate_property_names(self, geojson_file: Path) -> None:
        result = parse_geojson(geojson_file)
        soho = result.places[1]
        assert soho.name == "Soho Cafe"
        assert soho.url == "https://maps.google.com/?cid=456"

    def test_missing_coords(self, geojson_file: Path) -> None:
        result = parse_geojson(geojson_file)
        no_coords = result.places[2]
        assert no_coords.location is None

    def test_empty_geojson(self, geojson_empty: Path) -> None:
        result = parse_geojson(geojson_empty)
        assert len(result.places) == 0


class TestParseTakeout:
    """Tests for the auto-detect dispatcher."""

    def test_csv_dispatch(self, csv_english: Path) -> None:
        result = parse_takeout(csv_english)
        assert len(result.places) == 2

    def test_json_dispatch(self, geojson_file: Path) -> None:
        result = parse_takeout(geojson_file)
        assert len(result.places) == 3

    def test_unsupported_format(self, tmp_path: Path) -> None:
        fp = tmp_path / "data.xml"
        fp.write_text("<root/>")
        with pytest.raises(UnsupportedTakeoutFormatError):
            parse_takeout(fp)
