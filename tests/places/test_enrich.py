"""Tests for batch enrichment."""

from unittest.mock import MagicMock

from places_tools.models.place import Place
from places_tools.models.saved_place import SavedPlace
from places_tools.places.enrich import enrich_saved_places
from places_tools.places.exceptions import PlaceDetailsError
from places_tools.places.exceptions import PlaceNotFoundError


class TestEnrichSavedPlaces:
    """Tests for the enrich_saved_places helper."""

    def test_enrich_with_place_id(self) -> None:
        saved = [
            SavedPlace(
                name="Test",
                place_id="abc",
                note="good",
                list_name="Faves",
            ),
        ]
        mock_find = MagicMock()
        mock_details = MagicMock()
        mock_details.get.return_value = Place(place_id="abc", name="Test Place")

        result = enrich_saved_places(
            saved,
            find_client=mock_find,
            details_client=mock_details,
            rate_limit_delay=0,
        )

        assert len(result.enriched) == 1
        assert result.enriched[0].source_list == "Faves"
        assert result.enriched[0].user_note == "good"
        assert result.failed == []
        mock_find.find.assert_not_called()

    def test_enrich_resolves_missing_place_id(self) -> None:
        saved = [SavedPlace(name="Bordelaise")]
        mock_find = MagicMock()
        mock_find.find.return_value = "resolved_id"
        mock_details = MagicMock()
        mock_details.get.return_value = Place(
            place_id="resolved_id",
            name="Bordelaise",
        )

        result = enrich_saved_places(
            saved,
            find_client=mock_find,
            details_client=mock_details,
            rate_limit_delay=0,
        )

        assert len(result.enriched) == 1
        mock_find.find.assert_called_once_with("Bordelaise")

    def test_enrich_records_not_found(self) -> None:
        saved = [SavedPlace(name="Ghost")]
        mock_find = MagicMock()
        mock_find.find.side_effect = PlaceNotFoundError("Ghost", "ERROR")
        mock_details = MagicMock()

        result = enrich_saved_places(
            saved,
            find_client=mock_find,
            details_client=mock_details,
            rate_limit_delay=0,
        )

        assert result.enriched == []
        assert len(result.failed) == 1
        assert result.failed[0].reason == "not_found"

    def test_enrich_records_details_error(self) -> None:
        saved = [SavedPlace(name="Bad", place_id="bad_id")]
        mock_find = MagicMock()
        mock_details = MagicMock()
        mock_details.get.side_effect = PlaceDetailsError("bad_id", "ERROR")

        result = enrich_saved_places(
            saved,
            find_client=mock_find,
            details_client=mock_details,
            rate_limit_delay=0,
        )

        assert result.enriched == []
        assert len(result.failed) == 1
        assert result.failed[0].reason == "details_error"

    def test_enrich_records_zero_results(self) -> None:
        saved = [SavedPlace(name="Nothing")]
        mock_find = MagicMock()
        mock_find.find.return_value = None
        mock_details = MagicMock()

        result = enrich_saved_places(
            saved,
            find_client=mock_find,
            details_client=mock_details,
            rate_limit_delay=0,
        )

        assert result.enriched == []
        assert len(result.failed) == 1
        assert result.failed[0].reason == "zero_results"
