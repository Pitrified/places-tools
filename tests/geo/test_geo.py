"""Tests for geo utilities."""

import pytest

from places_tools.geo.bbox import BoundingBox
from places_tools.geo.bbox import filter_by_bbox
from places_tools.geo.clustering import cluster_by_address
from places_tools.geo.clustering import cluster_by_proximity
from places_tools.geo.haversine import haversine
from places_tools.models.address_component import AddressComponent
from places_tools.models.latlng import LatLng
from places_tools.models.place import Place


class TestHaversine:
    """Tests for haversine distance."""

    def test_same_point(self) -> None:
        a = LatLng(lat=51.5074, lng=-0.1278)
        assert haversine(a, a) == pytest.approx(0.0, abs=1e-6)

    def test_london_to_paris(self) -> None:
        london = LatLng(lat=51.5074, lng=-0.1278)
        paris = LatLng(lat=48.8566, lng=2.3522)
        dist = haversine(london, paris)
        # Known distance ~343 km
        assert 340 < dist < 350

    def test_symmetry(self) -> None:
        a = LatLng(lat=40.7128, lng=-74.0060)
        b = LatLng(lat=34.0522, lng=-118.2437)
        assert haversine(a, b) == pytest.approx(haversine(b, a))


class TestBoundingBox:
    """Tests for bounding box filtering."""

    def _make_place(self, lat: float, lng: float, name: str = "P") -> Place:
        return Place(
            place_id=f"id_{name}",
            name=name,
            location=LatLng(lat=lat, lng=lng),
        )

    def test_filter_inside(self) -> None:
        bbox = BoundingBox(
            sw=LatLng(lat=51.0, lng=-0.5),
            ne=LatLng(lat=52.0, lng=0.5),
        )
        places = [
            self._make_place(51.5, 0.0, "inside"),
            self._make_place(50.0, 0.0, "outside"),
        ]
        result = filter_by_bbox(places, bbox)
        assert len(result) == 1
        assert result[0].name == "inside"

    def test_filter_excludes_no_location(self) -> None:
        bbox = BoundingBox(
            sw=LatLng(lat=0, lng=0),
            ne=LatLng(lat=90, lng=180),
        )
        places = [Place(place_id="no_loc", name="No location")]
        result = filter_by_bbox(places, bbox)
        assert len(result) == 0

    def test_filter_boundary_inclusive(self) -> None:
        bbox = BoundingBox(
            sw=LatLng(lat=51.0, lng=-0.5),
            ne=LatLng(lat=52.0, lng=0.5),
        )
        places = [self._make_place(51.0, -0.5, "corner")]
        result = filter_by_bbox(places, bbox)
        assert len(result) == 1


class TestClusterByAddress:
    """Tests for address-based clustering."""

    def test_groups_by_locality(self) -> None:
        places = [
            Place(
                place_id="a",
                name="A",
                address_components=[
                    AddressComponent(
                        long_name="London",
                        short_name="London",
                        types=["locality"],
                    ),
                ],
            ),
            Place(
                place_id="b",
                name="B",
                address_components=[
                    AddressComponent(
                        long_name="Paris",
                        short_name="Paris",
                        types=["locality"],
                    ),
                ],
            ),
            Place(
                place_id="c",
                name="C",
                address_components=[
                    AddressComponent(
                        long_name="London",
                        short_name="London",
                        types=["locality"],
                    ),
                ],
            ),
        ]
        groups = cluster_by_address(places)
        assert len(groups["London"]) == 2
        assert len(groups["Paris"]) == 1

    def test_missing_address_goes_to_unknown(self) -> None:
        places = [Place(place_id="x", name="X")]
        groups = cluster_by_address(places)
        assert "Unknown" in groups
        assert len(groups["Unknown"]) == 1


class TestClusterByProximity:
    """Tests for proximity-based clustering."""

    def _make_place(self, lat: float, lng: float, name: str = "P") -> Place:
        return Place(
            place_id=f"id_{name}",
            name=name,
            location=LatLng(lat=lat, lng=lng),
        )

    def test_single_cluster(self) -> None:
        places = [
            self._make_place(51.500, -0.100, "A"),
            self._make_place(51.501, -0.101, "B"),
            self._make_place(51.502, -0.099, "C"),
        ]
        result = cluster_by_proximity(places, radius_km=1.0)
        assert len(result) == 1
        assert len(result[0].members) == 3

    def test_two_clusters(self) -> None:
        places = [
            self._make_place(51.500, -0.100, "London1"),
            self._make_place(51.501, -0.101, "London2"),
            self._make_place(48.856, 2.352, "Paris1"),
        ]
        result = cluster_by_proximity(places, radius_km=10.0)
        assert len(result) == 2

    def test_skips_no_location(self) -> None:
        places = [
            Place(place_id="no_loc", name="Ghost"),
            self._make_place(51.5, -0.1, "Real"),
        ]
        result = cluster_by_proximity(places, radius_km=1.0)
        total_members = sum(len(n.members) for n in result)
        assert total_members == 1

    def test_empty_input(self) -> None:
        result = cluster_by_proximity([], radius_km=1.0)
        assert result == []
