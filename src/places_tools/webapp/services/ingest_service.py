"""Ingest service: parse a Takeout upload and persist it."""

from __future__ import annotations

import contextlib
from pathlib import Path
import tempfile
from typing import TYPE_CHECKING

from loguru import logger as lg

from places_tools.takeout.parse_takeout import parse_takeout

if TYPE_CHECKING:
    from places_tools.webapp.services.storage_service import StorageService
    from places_tools.webapp.services.storage_service import StoredListMeta


class UnsupportedUploadError(ValueError):
    """Raised when an uploaded file extension is not supported."""

    def __init__(self, filename: str) -> None:
        """Initialise with the offending filename."""
        self.filename = filename
        super().__init__(f"Unsupported upload type: {filename}")


_SUPPORTED_SUFFIXES = {".csv", ".json", ".geojson"}


def ingest_upload(
    *,
    filename: str,
    content: bytes,
    storage: StorageService,
    list_name: str | None = None,
) -> StoredListMeta:
    """Parse an uploaded Takeout file and persist the resulting SavedList.

    Args:
        filename: Original filename (used for extension detection).
        content: Raw bytes of the uploaded file.
        storage: Storage service to persist into.
        list_name: Optional override for the list name.

    Returns:
        Metadata for the freshly stored list.

    Raises:
        UnsupportedUploadError: If the extension is not csv/json/geojson.
    """
    suffix = Path(filename).suffix.lower()
    if suffix not in _SUPPORTED_SUFFIXES:
        raise UnsupportedUploadError(filename)

    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(content)
        tmp_path = Path(tmp.name)
    try:
        saved_list = parse_takeout(tmp_path, list_name=list_name)
    finally:
        with contextlib.suppress(FileNotFoundError):
            tmp_path.unlink()

    meta = storage.save_list(saved_list)
    lg.info(
        f"Ingested {filename} as list {meta.list_id} "
        f"({meta.place_count} places)",
    )
    return meta
