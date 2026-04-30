"""Result type for batch enrichment.

A simple Pydantic model wrapping the successful enrichments and a list
of failed entries with a reason. Returned by both the sync
:func:`enrich_saved_places` and the async :func:`aenrich_saved_places`.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

from places_tools.models.place import Place  # noqa: TC001  (runtime: pydantic)
from places_tools.models.saved_place import (  # noqa: TC001  (runtime: pydantic)
    SavedPlace,
)

EnrichFailureReason = Literal["not_found", "zero_results", "details_error"]


class EnrichFailure(BaseModel):
    """A single failure during batch enrichment.

    Attributes:
        saved_place:
            The original saved place that could not be enriched.
        reason:
            Machine-readable reason for the failure.
        detail:
            Optional human-readable detail (e.g. API status string).
    """

    saved_place: SavedPlace
    reason: EnrichFailureReason
    detail: str | None = None


class EnrichResult(BaseModel):
    """Outcome of a batch enrichment call.

    Attributes:
        enriched:
            Successfully enriched places.
        failed:
            Failures with their reasons.
    """

    enriched: list[Place]
    failed: list[EnrichFailure]
