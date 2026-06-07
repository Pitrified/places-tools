"""Keyword + geo search over stored places.

No FTS5, no DB. Loads every stored ``SavedList`` into memory at call time and
filters. Fine for the personal-scale data sizes targeted by this app.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from places_tools.geo.bbox import BoundingBox
from places_tools.geo.bbox import filter_by_bbox
from places_tools.geo.haversine import haversine
from places_tools.models.latlng import LatLng
from places_tools.models.place import Place
from places_tools.models.saved_place import SavedPlace

if TYPE_CHECKING:
    from places_tools.webapp.services.storage_service import StorageService


@dataclass(frozen=True, slots=True)
class SearchHit:
    """A single search result."""

    place_id: str | None
    name: str
    address: str | None
    location: LatLng | None
    list_name: str | None
    note: str | None
    distance_km: float | None
    enriched: bool


@dataclass(frozen=True, slots=True)
class GeoFilter:
    """Optional geographic filter for ``search``."""

    bbox: BoundingBox | None = None
    near: LatLng | None = None
    radius_km: float | None = None


def _matches_keyword(needle: str, hit: SearchHit) -> bool:
    """Case-insensitive substring match over name/address/note."""
    needle = needle.lower().strip()
    if not needle:
        return True
    fields = (hit.name, hit.address or "", hit.note or "")
    return any(needle in f.lower() for f in fields)


def _saved_to_hit(sp: SavedPlace, *, enriched: bool = False) -> SearchHit:
    return SearchHit(
        place_id=sp.place_id,
        name=sp.name,
        address=None,
        location=sp.location,
        list_name=sp.list_name,
        note=sp.note,
        distance_km=None,
        enriched=enriched,
    )


def _place_to_hit(p: Place) -> SearchHit:
    return SearchHit(
        place_id=p.place_id,
        name=p.name,
        address=p.formatted_address,
        location=p.location,
        list_name=p.source_list,
        note=p.user_note,
        distance_km=None,
        enriched=True,
    )


class SearchService:
    """In-memory keyword + geo search over stored data."""

    def __init__(self, storage: StorageService) -> None:
        """Initialise with a storage backend.

        Args:
            storage: Storage service to read from.
        """
        self.storage = storage

    def all_hits(self) -> list[SearchHit]:
        """Return one ``SearchHit`` per known place across all lists.

        Enriched places (stored under ``places/``) shadow the raw saved-place
        entries by ``place_id``.
        """
        enriched_index: dict[str, Place] = {
            p.place_id: p for p in self.storage.all_places()
        }
        hits: list[SearchHit] = []
        seen_ids: set[str] = set()

        for meta in self.storage.list_all():
            saved_list = self.storage.load_list(meta.list_id)
            for sp in saved_list.places:
                if sp.place_id and sp.place_id in enriched_index:
                    if sp.place_id in seen_ids:
                        continue
                    hits.append(_place_to_hit(enriched_index[sp.place_id]))
                    seen_ids.add(sp.place_id)
                else:
                    if sp.place_id and sp.place_id in seen_ids:
                        continue
                    hits.append(_saved_to_hit(sp))
                    if sp.place_id:
                        seen_ids.add(sp.place_id)
        return hits

    def search(
        self,
        *,
        query: str = "",
        geo: GeoFilter | None = None,
        limit: int | None = 200,
    ) -> list[SearchHit]:
        """Run a keyword + geo filter.

        Args:
            query: Case-insensitive substring against name/address/note.
            geo: Optional bounding box or near+radius filter.
            limit: Cap on the number of returned hits.

        Returns:
            Matching ``SearchHit``s, nearest first when ``geo.near`` is set,
            otherwise stable order.
        """
        hits = [h for h in self.all_hits() if _matches_keyword(query, h)]

        if geo and geo.bbox is not None:
            placeholder = [
                Place(place_id=h.place_id or h.name, name=h.name, location=h.location)
                for h in hits
                if h.location is not None
            ]
            in_bbox = {p.place_id for p in filter_by_bbox(placeholder, geo.bbox)}
            hits = [
                h
                for h in hits
                if h.location is not None and (h.place_id or h.name) in in_bbox
            ]

        if geo and geo.near is not None:
            scored: list[SearchHit] = []
            for h in hits:
                if h.location is None:
                    continue
                d = haversine(geo.near, h.location)
                if geo.radius_km is not None and d > geo.radius_km:
                    continue
                scored.append(
                    SearchHit(
                        place_id=h.place_id,
                        name=h.name,
                        address=h.address,
                        location=h.location,
                        list_name=h.list_name,
                        note=h.note,
                        distance_km=d,
                        enriched=h.enriched,
                    ),
                )
            scored.sort(key=lambda x: x.distance_km if x.distance_km is not None else 0)
            hits = scored

        if limit is not None:
            hits = hits[:limit]
        return hits
