"""CSV parser for Google Takeout saved places exports.

Google Takeout CSV files have header rows that may be in English or Italian.
This parser normalizes both variants into ``SavedPlace`` / ``SavedList``
models.

Known column mappings:
    English: Title, Note, URL, Comment, Created, Updated
    Italian: Titolo, Nota, URL, Commento, Data di creazione, Aggiornato
"""

import csv
from datetime import datetime
from pathlib import Path

from loguru import logger as lg

from places_tools.models.saved_list import SavedList
from places_tools.models.saved_place import SavedPlace
from places_tools.takeout.url_utils import extract_place_id_from_url

# Maps known header variants to canonical field names.
_HEADER_MAP: dict[str, str] = {
    # English
    "title": "name",
    "note": "note",
    "url": "url",
    "comment": "note",
    "created": "saved_at",
    "updated": "saved_at",
    # Italian
    "titolo": "name",
    "nota": "note",
    "commento": "note",
    "data di creazione": "saved_at",
    "aggiornato": "saved_at",
}


def _parse_timestamp(raw: str | None) -> datetime | None:
    """Parse a Takeout timestamp string into a ``datetime``.

    Accepts ISO-8601 strings (Google Takeout uses this for timestamps).
    Returns ``None`` if ``raw`` is missing or unparseable.

    Args:
        raw: Raw cell value from the CSV.

    Returns:
        Parsed ``datetime`` or ``None``.
    """
    if not raw:
        return None
    try:
        # ``datetime.fromisoformat`` in 3.11+ handles a trailing ``Z``.
        normalised = raw.rstrip().replace("Z", "+00:00")
        return datetime.fromisoformat(normalised)
    except ValueError:
        lg.debug(f"Unparseable timestamp: {raw!r}")
        return None


def _normalize_headers(raw_headers: list[str]) -> dict[int, str]:
    """Map column indices to canonical field names.

    Args:
        raw_headers: Header strings from the CSV file.

    Returns:
        Dict mapping column index to canonical field name.
    """
    mapping: dict[int, str] = {}
    for idx, header in enumerate(raw_headers):
        canonical = _HEADER_MAP.get(header.strip().lower())
        if canonical:
            mapping[idx] = canonical
        elif header.strip().lower() == "url":
            mapping[idx] = "url"
    return mapping


def parse_csv(
    path: Path,
    list_name: str | None = None,
) -> SavedList:
    """Parse a Google Takeout CSV file into a ``SavedList``.

    Args:
        path: Path to the CSV file.
        list_name: Name for the resulting list. Defaults to the file stem.

    Returns:
        A ``SavedList`` containing parsed ``SavedPlace`` entries.
    """
    resolved_name = list_name or path.stem
    places: list[SavedPlace] = []

    with path.open(encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        raw_headers = next(reader, None)
        if raw_headers is None:
            lg.warning(f"Empty CSV file: {path}")
            return SavedList(name=resolved_name, places=[])

        col_map = _normalize_headers(raw_headers)
        if not col_map:
            lg.warning(f"No recognized headers in CSV: {raw_headers}")
            return SavedList(name=resolved_name, places=[])

        for row in reader:
            fields: dict[str, str] = {}
            for idx, field_name in col_map.items():
                # First non-empty match for each canonical field wins, so
                # ``Note`` takes priority over ``Comment`` when both columns
                # are present.
                if field_name in fields:
                    continue
                if idx < len(row) and row[idx].strip():
                    fields[field_name] = row[idx].strip()

            name = fields.get("name")
            if not name:
                continue

            url = fields.get("url")
            saved_at = _parse_timestamp(fields.get("saved_at"))

            places.append(
                SavedPlace(
                    name=name,
                    place_id=extract_place_id_from_url(url),
                    url=url,
                    note=fields.get("note"),
                    list_name=resolved_name,
                    saved_at=saved_at,
                ),
            )

    lg.info(f"Parsed {len(places)} places from CSV: {path.name}")
    return SavedList(name=resolved_name, places=places)
