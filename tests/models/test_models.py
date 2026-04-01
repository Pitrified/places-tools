"""Tests for canonical Pydantic models."""

from datetime import UTC
from datetime import datetime

from places_tools.models.address_component import AddressComponent
from places_tools.models.latlng import LatLng
from places_tools.models.neighbourhood import Neighbourhood
from places_tools.models.opening_hours import OpeningHours
from places_tools.models.place import Place
from places_tools.models.saved_list import SavedList
from places_tools.models.saved_place import SavedPlace


class TestLatLng:
    """Tests for the LatLng model."""

    def test_create(self) -> None:
        coord = LatLng(lat=51.5074, lng=-0.1278)
        assert coord.lat == 51.5074
        assert coord.lng == -0.1278


class TestAddressComponent:
    """Tests for the AddressComponent model."""

    def test_create(self) -> None:
        ac = AddressComponent(
            long_name="London",
            short_name="London",
            types=["locality", "political"],
        )
        assert ac.long_name == "London"
        assert ac.types == ["locality", "political"]


class TestOpeningHours:
    """Tests for the OpeningHours model."""

    def test_defaults_none(self) -> None:
        oh = OpeningHours()
        assert oh.open_now is None
        assert oh.periods is None
        assert oh.weekday_text is None

    def test_with_data(self) -> None:
        oh = OpeningHours(
            open_now=True,
            weekday_text=["Monday: 9:00 AM - 5:00 PM"],
        )
        assert oh.open_now is True
        assert oh.weekday_text is not None
        assert len(oh.weekday_text) == 1


class TestSavedPlace:
    """Tests for the SavedPlace model."""

    def test_minimal(self) -> None:
        sp = SavedPlace(name="Test Place")
        assert sp.name == "Test Place"
        assert sp.place_id is None
        assert sp.url is None

    def test_full(self) -> None:
        now = datetime.now(tz=UTC)
        sp = SavedPlace(
            name="Bordelaise",
            place_id="ChIJyy1_VgoGdkgRjH9g_yXF4ss",
            url="https://maps.google.com/?cid=123",
            note="Great wine bar",
            list_name="Want to go",
            location=LatLng(lat=51.5, lng=-0.1),
            saved_at=now,
        )
        assert sp.place_id == "ChIJyy1_VgoGdkgRjH9g_yXF4ss"
        assert sp.location is not None
        assert sp.location.lat == 51.5


class TestPlace:
    """Tests for the Place model."""

    def test_minimal(self) -> None:
        p = Place(place_id="abc123", name="Test")
        assert p.place_id == "abc123"
        assert p.visited is False
        assert p.rating is None

    def test_full(self) -> None:
        p = Place(
            place_id="abc123",
            name="Test Restaurant",
            formatted_address="123 Main St, London",
            address_components=[
                AddressComponent(
                    long_name="London",
                    short_name="London",
                    types=["locality"],
                ),
            ],
            location=LatLng(lat=51.5, lng=-0.1),
            types=["restaurant"],
            rating=4.5,
            user_ratings_total=200,
            price_level=2,
            editorial_summary="Great food",
            website="https://example.com",
            phone="+44 20 1234 5678",
            photos=["photo_ref_1"],
            visited=True,
        )
        assert p.rating == 4.5
        assert p.visited is True
        assert p.address_components is not None
        assert len(p.address_components) == 1


class TestSavedList:
    """Tests for the SavedList model."""

    def test_create(self) -> None:
        sl = SavedList(
            name="Want to go",
            places=[
                SavedPlace(name="Place A"),
                SavedPlace(name="Place B"),
            ],
        )
        assert sl.name == "Want to go"
        assert len(sl.places) == 2


class TestNeighbourhood:
    """Tests for the Neighbourhood model."""

    def test_create(self) -> None:
        n = Neighbourhood(
            name="Soho",
            center=LatLng(lat=51.5137, lng=-0.1366),
            members=[Place(place_id="abc", name="P1")],
        )
        assert n.name == "Soho"
        assert len(n.members) == 1
