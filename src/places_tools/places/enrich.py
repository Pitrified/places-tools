"""Batch enrichment helpers for saved places.

Take a list of :class:`SavedPlace` entries (possibly without ``place_id``),
resolve each via Find Place, fetch full details via Place Details, and
return both the enriched :class:`Place` objects and a structured list of
failures.

Two variants are provided:

- :func:`enrich_saved_places` - synchronous, suitable for scripts and
  notebooks.
- :func:`aenrich_saved_places` - asynchronous, suitable for FastAPI
  endpoints or any caller that already runs an event loop.
"""

from __future__ import annotations

import asyncio
import time
from typing import TYPE_CHECKING

from loguru import logger as lg

from places_tools.places.enrich_result import EnrichFailure
from places_tools.places.enrich_result import EnrichResult
from places_tools.places.exceptions import PlaceDetailsError
from places_tools.places.exceptions import PlaceNotFoundError
from places_tools.places.place_field import DEFAULT_FIELDS
from places_tools.places.place_field import PlaceField

if TYPE_CHECKING:
    from places_tools.models.place import Place
    from places_tools.models.saved_place import SavedPlace
    from places_tools.places.async_find_place_client import AsyncFindPlaceClient
    from places_tools.places.async_place_details_client import AsyncPlaceDetailsClient
    from places_tools.places.find_place_client import FindPlaceClient
    from places_tools.places.place_details_client import PlaceDetailsClient


def enrich_saved_places(
    places: list[SavedPlace],
    find_client: FindPlaceClient,
    details_client: PlaceDetailsClient,
    fields: frozenset[PlaceField] = DEFAULT_FIELDS,
    rate_limit_delay: float = 0.1,
) -> EnrichResult:
    """Enrich a list of saved places with full details from the Places API.

    For each :class:`SavedPlace`:

    1. If ``place_id`` is missing, resolve it via :class:`FindPlaceClient`.
    2. Fetch full details via :class:`PlaceDetailsClient`.
    3. Copy ``source_list`` and ``user_note`` from the saved entry into
       a fresh :class:`Place` via ``model_copy(update=...)``.

    Failures are collected into :class:`EnrichResult.failed` rather than
    swallowed, so callers can surface or retry them.

    Args:
        places: Saved places to enrich.
        find_client: Client for Find Place lookups.
        details_client: Client for Place Details lookups.
        fields: Fields to request from the Details API.
        rate_limit_delay: Seconds to wait between API calls.

    Returns:
        An :class:`EnrichResult` with both successes and failures.
    """
    enriched: list[Place] = []
    failed: list[EnrichFailure] = []

    for saved in places:
        place_id = saved.place_id

        if place_id is None:
            try:
                place_id = find_client.find(saved.name)
            except PlaceNotFoundError as exc:
                lg.warning(f"Could not find place_id for: {saved.name}")
                failed.append(
                    EnrichFailure(
                        saved_place=saved,
                        reason="not_found",
                        detail=exc.status,
                    ),
                )
                continue
            if place_id is None:
                lg.warning(f"No results for: {saved.name}")
                failed.append(
                    EnrichFailure(saved_place=saved, reason="zero_results"),
                )
                continue
            if rate_limit_delay > 0:
                time.sleep(rate_limit_delay)

        try:
            place = details_client.get(place_id, fields=fields)
        except PlaceDetailsError as exc:
            lg.warning(f"Could not fetch details for place_id: {place_id}")
            failed.append(
                EnrichFailure(
                    saved_place=saved,
                    reason="details_error",
                    detail=exc.status,
                ),
            )
            continue

        # Carry over saved-place metadata via model_copy for clarity.
        enriched_place = place.model_copy(
            update={
                "source_list": saved.list_name,
                "user_note": saved.note,
            },
        )
        enriched.append(enriched_place)

        if rate_limit_delay > 0:
            time.sleep(rate_limit_delay)

    lg.info(f"Enriched {len(enriched)}/{len(places)} places ({len(failed)} failed)")
    return EnrichResult(enriched=enriched, failed=failed)


async def aenrich_saved_places(
    places: list[SavedPlace],
    find_client: AsyncFindPlaceClient,
    details_client: AsyncPlaceDetailsClient,
    fields: frozenset[PlaceField] = DEFAULT_FIELDS,
    rate_limit_delay: float = 0.1,
) -> EnrichResult:
    """Async variant of :func:`enrich_saved_places`.

    Args:
        places: Saved places to enrich.
        find_client: Async Find Place client.
        details_client: Async Place Details client.
        fields: Fields to request from the Details API.
        rate_limit_delay: Seconds to wait between API calls.

    Returns:
        An :class:`EnrichResult` with both successes and failures.
    """
    enriched: list[Place] = []
    failed: list[EnrichFailure] = []

    for saved in places:
        place_id = saved.place_id

        if place_id is None:
            try:
                place_id = await find_client.find(saved.name)
            except PlaceNotFoundError as exc:
                lg.warning(f"Could not find place_id for: {saved.name}")
                failed.append(
                    EnrichFailure(
                        saved_place=saved,
                        reason="not_found",
                        detail=exc.status,
                    ),
                )
                continue
            if place_id is None:
                lg.warning(f"No results for: {saved.name}")
                failed.append(
                    EnrichFailure(saved_place=saved, reason="zero_results"),
                )
                continue
            if rate_limit_delay > 0:
                await asyncio.sleep(rate_limit_delay)

        try:
            place = await details_client.get(place_id, fields=fields)
        except PlaceDetailsError as exc:
            lg.warning(f"Could not fetch details for place_id: {place_id}")
            failed.append(
                EnrichFailure(
                    saved_place=saved,
                    reason="details_error",
                    detail=exc.status,
                ),
            )
            continue

        enriched_place = place.model_copy(
            update={
                "source_list": saved.list_name,
                "user_note": saved.note,
            },
        )
        enriched.append(enriched_place)

        if rate_limit_delay > 0:
            await asyncio.sleep(rate_limit_delay)

    lg.info(f"Enriched {len(enriched)}/{len(places)} places ({len(failed)} failed)")
    return EnrichResult(enriched=enriched, failed=failed)
