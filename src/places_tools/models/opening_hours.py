"""Opening hours model from the Google Places API."""

from typing import Any

from pydantic import BaseModel


class OpeningHours(BaseModel):
    """Opening hours for a place.

    Attributes:
        open_now:
            Whether the place is currently open, if available.
        periods:
            Raw period data from the API. Each period is a dict with
            ``open`` and optionally ``close`` keys containing ``day``
            and ``time`` values.
        weekday_text:
            Human-readable opening hours per weekday
            (e.g. ``["Monday: 9:00 AM - 5:00 PM", ...]``).
    """

    open_now: bool | None = None
    periods: list[dict[str, Any]] | None = None
    weekday_text: list[str] | None = None
