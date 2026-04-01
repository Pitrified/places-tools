"""Batch enrichment helper for saved places.

Takes a list of ``SavedPlace`` entries (possibly without ``place_id``),
resolves them via Find Place, fetches full details, and returns enriched
``Place`` objects.
"""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

from loguru import logger as lg

from places_tools.places.exceptions import PlaceDetailsError
from places_tools.places.exceptions import PlaceNotFoundError
from places_tools.places.place_field import DEFAULT_FIELDS
from places_tools.places.place_field import PlaceField

if TYPE_CHECKING:
    from places_tools.models.place import Place
    from places_tools.models.saved_place import SavedPlace
    from places_tools.places.find_place_client import FindPlaceClient
    from places_tools.places.place_details_client import PlaceDetailsClient


def enrich_saved_places(
    places: list[SavedPlace],
    find_client: FindPlaceClient,
    details_client: PlaceDetailsClient,
    fields: frozenset[PlaceField] = DEFAULT_FIELDS,
    rate_limit_delay: float = 0.1,
) -> list[Place]:
    """Enrich a list of saved places with full details from the Places API.

    For each ``SavedPlace``:
    1. If ``place_id`` is missing, resolve it via ``FindPlaceClient``.
    2. Fetch full details via ``PlaceDetailsClient``.
    3. Copy ``source_list`` and ``user_note`` from the saved entry.

    Places that cannot be resolved or fetched are skipped with a warning.

    Args:
        places: Saved places to enrich.
        find_client: Client for Find Place lookups.
        details_client: Client for Place Details lookups.
        fields: Fields to request from the Details API.
        rate_limit_delay: Seconds to wait between API calls.

    Returns:
        A list of enriched ``Place`` objects.
    """
    enriched: list[Place] = []

    for saved in places:
        place_id = saved.place_id

        # Resolve place_id if missing
        if place_id is None:
            try:
                place_id = find_client.find(saved.name)
            except PlaceNotFoundError:
                lg.warning(f"Could not find place_id for: {saved.name}")
                continue
            if place_id is None:
                lg.warning(f"No results for: {saved.name}")
                continue
            if rate_limit_delay > 0:
                time.sleep(rate_limit_delay)

        # Fetch details
        try:
            place = details_client.get(place_id, fields=fields)
        except PlaceDetailsError:
            lg.warning(f"Could not fetch details for place_id: {place_id}")
            continue

        # Carry over saved-place metadata
        place.source_list = saved.list_name
        place.user_note = saved.note

        enriched.append(place)

        if rate_limit_delay > 0:
            time.sleep(rate_limit_delay)

    lg.info(f"Enriched {len(enriched)}/{len(places)} places")
    return enriched
