"""JSON-on-disk storage for ingested SavedLists and enriched Places.

Layout under ``paths.webapp_data_fol``::

    webapp/
      lists/
        <list_id>.json        # SavedList payload + metadata
      places/
        <place_id>.json       # Place payload (enriched, optional)

A ``list_id`` is a URL-safe slug derived from the list name plus a short
timestamp suffix, so duplicate names do not collide.
"""

from __future__ import annotations

import contextlib
from dataclasses import dataclass
from datetime import UTC
from datetime import datetime
import json
import os
from pathlib import Path
import re
import tempfile

from loguru import logger as lg

from places_tools.models.place import Place
from places_tools.models.saved_list import SavedList

_SLUG_RE = re.compile(r"[^a-z0-9]+")


class ListNotFoundError(KeyError):
    """Raised when a list_id has no stored file."""


class PlaceNotFoundError(KeyError):
    """Raised when a place_id has no stored file."""


@dataclass
class StoredListMeta:
    """Lightweight metadata about a stored SavedList."""

    list_id: str
    name: str
    place_count: int
    ingested_at: datetime


def _slugify(value: str) -> str:
    """Turn an arbitrary string into a filesystem-safe lower-case slug."""
    return _SLUG_RE.sub("-", value.lower()).strip("-") or "list"


def _atomic_write(path: Path, data: str) -> None:
    """Write ``data`` to ``path`` atomically (write-tmp + os.replace)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=str(path.parent),
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(data)
        tmp_path.replace(path)
    except Exception:
        with contextlib.suppress(OSError):
            tmp_path.unlink()
        raise


class StorageService:
    """JSON-on-disk repository for SavedList and enriched Place objects."""

    def __init__(self, root: Path) -> None:
        """Initialise the storage at ``root`` (creates subfolders on demand).

        Args:
            root: Webapp data folder (e.g. ``paths.webapp_data_fol``).
        """
        self.root = root
        self.lists_fol = root / "lists"
        self.places_fol = root / "places"
        self.lists_fol.mkdir(parents=True, exist_ok=True)
        self.places_fol.mkdir(parents=True, exist_ok=True)

    # ---- SavedList ----

    def save_list(self, saved_list: SavedList) -> StoredListMeta:
        """Persist a SavedList and return its metadata.

        Args:
            saved_list: Parsed Takeout list to store.

        Returns:
            Metadata about the freshly stored list.
        """
        ts = datetime.now(tz=UTC)
        slug = _slugify(saved_list.name)
        list_id = f"{slug}-{ts.strftime('%Y%m%d-%H%M%S')}"
        payload = {
            "list_id": list_id,
            "name": saved_list.name,
            "place_count": len(saved_list.places),
            "ingested_at": ts.isoformat(),
            "saved_list": saved_list.model_dump(mode="json"),
        }
        path = self.lists_fol / f"{list_id}.json"
        _atomic_write(path, json.dumps(payload, ensure_ascii=False, indent=2))
        lg.info(f"Saved list {list_id} ({len(saved_list.places)} places) -> {path}")
        return StoredListMeta(
            list_id=list_id,
            name=saved_list.name,
            place_count=len(saved_list.places),
            ingested_at=ts,
        )

    def load_list(self, list_id: str) -> SavedList:
        """Load a SavedList by id.

        Args:
            list_id: Identifier returned by ``save_list``.

        Returns:
            The reconstructed ``SavedList``.

        Raises:
            ListNotFoundError: If the list does not exist.
        """
        path = self.lists_fol / f"{list_id}.json"
        if not path.is_file():
            raise ListNotFoundError(list_id)
        payload = json.loads(path.read_text(encoding="utf-8"))
        return SavedList.model_validate(payload["saved_list"])

    def load_list_meta(self, list_id: str) -> StoredListMeta:
        """Load only the metadata block of a stored list."""
        path = self.lists_fol / f"{list_id}.json"
        if not path.is_file():
            raise ListNotFoundError(list_id)
        payload = json.loads(path.read_text(encoding="utf-8"))
        return StoredListMeta(
            list_id=payload["list_id"],
            name=payload["name"],
            place_count=payload["place_count"],
            ingested_at=datetime.fromisoformat(payload["ingested_at"]),
        )

    def list_all(self) -> list[StoredListMeta]:
        """Return metadata for every stored list, newest first."""
        out: list[StoredListMeta] = []
        for path in self.lists_fol.glob("*.json"):
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
                out.append(
                    StoredListMeta(
                        list_id=payload["list_id"],
                        name=payload["name"],
                        place_count=payload["place_count"],
                        ingested_at=datetime.fromisoformat(payload["ingested_at"]),
                    ),
                )
            except (OSError, json.JSONDecodeError, KeyError) as exc:
                lg.warning(f"Skipping malformed list file {path}: {exc}")
        out.sort(key=lambda m: m.ingested_at, reverse=True)
        return out

    def delete_list(self, list_id: str) -> None:
        """Delete a stored list (no-op if missing)."""
        path = self.lists_fol / f"{list_id}.json"
        with contextlib.suppress(FileNotFoundError):
            path.unlink()

    # ---- Place ----

    def save_place(self, place: Place) -> None:
        """Persist an enriched ``Place`` keyed by ``place_id``."""
        path = self.places_fol / f"{place.place_id}.json"
        _atomic_write(
            path,
            json.dumps(place.model_dump(mode="json"), ensure_ascii=False, indent=2),
        )

    def load_place(self, place_id: str) -> Place:
        """Load an enriched ``Place`` by id.

        Raises:
            PlaceNotFoundError: If the place is not stored.
        """
        path = self.places_fol / f"{place_id}.json"
        if not path.is_file():
            raise PlaceNotFoundError(place_id)
        return Place.model_validate_json(path.read_text(encoding="utf-8"))

    def has_place(self, place_id: str) -> bool:
        """Return True if an enriched ``Place`` is stored for the given id."""
        return (self.places_fol / f"{place_id}.json").is_file()

    def all_places(self) -> list[Place]:
        """Return every stored enriched ``Place`` (unordered)."""
        out: list[Place] = []
        for path in self.places_fol.glob("*.json"):
            try:
                out.append(Place.model_validate_json(path.read_text(encoding="utf-8")))
            except (OSError, ValueError) as exc:
                lg.warning(f"Skipping malformed place file {path}: {exc}")
        return out
