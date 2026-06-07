"""Pydantic request/response schemas for the webapp HTTP API."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from places_tools.models.latlng import LatLng


class IngestResponse(BaseModel):
    """Response returned by the ingest endpoint."""

    list_id: str
    name: str
    place_count: int
    ingested_at: datetime


class ListSummary(BaseModel):
    """Summary record for a stored SavedList."""

    list_id: str
    name: str
    place_count: int
    ingested_at: datetime


class SearchHitOut(BaseModel):
    """A single hit returned by the search endpoint."""

    place_id: str | None = None
    name: str
    address: str | None = None
    location: LatLng | None = None
    list_name: str | None = None
    note: str | None = None
    distance_km: float | None = None
    enriched: bool = False


class SearchResponse(BaseModel):
    """Search endpoint response envelope."""

    query: str
    count: int
    hits: list[SearchHitOut]
