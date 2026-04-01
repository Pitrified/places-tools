"""Auto-detect and parse Google Takeout exports.

Dispatches to the CSV or GeoJSON parser based on file extension and content.
"""

from pathlib import Path

from places_tools.models.saved_list import SavedList
from places_tools.takeout.csv_parser import parse_csv
from places_tools.takeout.geojson_parser import parse_geojson


class UnsupportedTakeoutFormatError(Exception):
    """Raised when a Takeout file has an unrecognized format."""

    def __init__(self, path: Path) -> None:
        """Initialize with the unsupported file path."""
        self.path = path
        super().__init__(f"Unsupported Takeout format: {path.suffix} ({path})")


def parse_takeout(
    path: Path,
    list_name: str | None = None,
) -> SavedList:
    """Parse a Google Takeout export file, auto-detecting the format.

    Dispatches to ``parse_csv`` for ``.csv`` files and ``parse_geojson``
    for ``.json`` / ``.geojson`` files.

    Args:
        path: Path to the export file.
        list_name: Optional name for the resulting list.

    Returns:
        A ``SavedList`` with parsed places.

    Raises:
        UnsupportedTakeoutFormatError: If the file extension is not
            recognized.
    """
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return parse_csv(path, list_name=list_name)
    if suffix in {".json", ".geojson"}:
        return parse_geojson(path, list_name=list_name)
    raise UnsupportedTakeoutFormatError(path)
