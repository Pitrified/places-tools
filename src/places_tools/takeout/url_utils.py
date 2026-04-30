"""Helpers for extracting Google Place IDs from Google Maps URLs.

Google Takeout exports embed several URL formats. The exact ``place_id``
is sometimes available directly (``place_id:ChIJ...`` or
``!1s0x...:0x...``); the short ``maps.app.goo.gl`` form requires a
network request to expand. This module offers a best-effort, network-free
extractor.
"""

from __future__ import annotations

import re
from urllib.parse import parse_qs
from urllib.parse import urlparse

# Matches strings like "place_id:ChIJabc123..."
_PLACE_ID_QUERY_RE = re.compile(r"place_id:([A-Za-z0-9_\-]+)")
# Matches the !1s segment in /maps/place/ URLs.
_PLACE_ID_BANG_RE = re.compile(r"!1s([A-Za-z0-9_\-]+)")


def extract_place_id_from_url(url: str | None) -> str | None:
    """Best-effort extraction of a ``place_id`` from a Google Maps URL.

    Handles three common shapes:

    - ``...?q=place_id:ChIJ...`` query parameter form.
    - ``...!1sChIJ...`` path-segment form.
    - ``...&query_place_id=ChIJ...`` legacy form.

    Args:
        url: A Google Maps URL or ``None``.

    Returns:
        The extracted place id, or ``None`` if no recognisable id is
        present in the URL.
    """
    if not url:
        return None

    parsed = urlparse(url)
    query = parse_qs(parsed.query)

    # ?q=place_id:ChIJ...
    for q_value in query.get("q", []):
        match = _PLACE_ID_QUERY_RE.search(q_value)
        if match:
            return match.group(1)

    # ?query_place_id=ChIJ...
    if query.get("query_place_id"):
        candidate = query["query_place_id"][0]
        if candidate:
            return candidate

    # /maps/place/.../!1sChIJ...
    bang_match = _PLACE_ID_BANG_RE.search(parsed.path)
    if bang_match:
        return bang_match.group(1)

    return None
