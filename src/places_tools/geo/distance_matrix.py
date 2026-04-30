"""Google Distance Matrix API client.

Wraps the Distance Matrix endpoint to return durations (in seconds) and
distances (in metres) for matrices of origins and destinations. Designed
for trip-planning callers that need walking/transit/driving times
between many places at once.

Mode is passed through verbatim to the API and accepts the standard
Google values: ``"driving"``, ``"walking"``, ``"bicycling"``, ``"transit"``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from typing import Any
from typing import Literal
from typing import Self

from loguru import logger as lg

from places_tools.places.http import build_sync_client

if TYPE_CHECKING:
    import httpx

    from places_tools.models.latlng import LatLng

_DISTANCE_MATRIX_URL = "https://maps.googleapis.com/maps/api/distancematrix/json"

TravelMode = Literal["driving", "walking", "bicycling", "transit"]


class DistanceMatrixError(Exception):
    """Raised when the Distance Matrix API returns an error status."""

    def __init__(self, status: str) -> None:
        """Initialize with the API status string."""
        self.status = status
        super().__init__(f"Distance Matrix failed: status={status}")


def _format_latlng(point: LatLng) -> str:
    """Format a ``LatLng`` as ``"lat,lng"`` for the Distance Matrix API."""
    return f"{point.lat},{point.lng}"


class DistanceMatrixClient:
    """Client for the Google Distance Matrix API.

    Args:
        api_key: Google Maps API key (plain string).
        http_client: Optional preconfigured ``httpx.Client``. If ``None``
            a default client with timeout and retries is created and
            owned by this instance.
    """

    def __init__(
        self,
        api_key: str,
        http_client: httpx.Client | None = None,
    ) -> None:
        """Initialize with API key and optional HTTP client."""
        self._api_key = api_key
        self._http = http_client if http_client is not None else build_sync_client()
        self._owns_http = http_client is None

    def close(self) -> None:
        """Close the underlying HTTP client if owned by this instance."""
        if self._owns_http:
            self._http.close()

    def __enter__(self) -> Self:
        """Enter context manager."""
        return self

    def __exit__(self, *_exc: object) -> None:
        """Exit context manager and close the HTTP client if owned."""
        self.close()

    def get_durations(
        self,
        origins: list[LatLng],
        destinations: list[LatLng],
        mode: TravelMode = "walking",
    ) -> list[list[int | None]]:
        """Return a duration matrix in seconds.

        Each entry ``matrix[i][j]`` is the travel time from ``origins[i]``
        to ``destinations[j]`` in seconds, or ``None`` if the API could
        not compute a route for that pair.

        Args:
            origins: Origin coordinates.
            destinations: Destination coordinates.
            mode: Travel mode.

        Returns:
            A 2D matrix of durations.

        Raises:
            DistanceMatrixError: If the top-level API status is not ``OK``.
        """
        data = self._call(origins, destinations, mode)
        rows: list[list[int | None]] = []
        for row in data.get("rows", []):
            elements = row.get("elements", [])
            row_out: list[int | None] = []
            for element in elements:
                if element.get("status") == "OK":
                    row_out.append(element.get("duration", {}).get("value"))
                else:
                    row_out.append(None)
            rows.append(row_out)
        return rows

    def get_distances(
        self,
        origins: list[LatLng],
        destinations: list[LatLng],
        mode: TravelMode = "walking",
    ) -> list[list[int | None]]:
        """Return a distance matrix in metres.

        Args:
            origins: Origin coordinates.
            destinations: Destination coordinates.
            mode: Travel mode.

        Returns:
            A 2D matrix of distances in metres, with ``None`` for
            unreachable pairs.

        Raises:
            DistanceMatrixError: If the top-level API status is not ``OK``.
        """
        data = self._call(origins, destinations, mode)
        rows: list[list[int | None]] = []
        for row in data.get("rows", []):
            elements = row.get("elements", [])
            row_out: list[int | None] = []
            for element in elements:
                if element.get("status") == "OK":
                    row_out.append(element.get("distance", {}).get("value"))
                else:
                    row_out.append(None)
            rows.append(row_out)
        return rows

    def _call(
        self,
        origins: list[LatLng],
        destinations: list[LatLng],
        mode: TravelMode,
    ) -> dict[str, Any]:
        params = {
            "origins": "|".join(_format_latlng(o) for o in origins),
            "destinations": "|".join(_format_latlng(d) for d in destinations),
            "mode": mode,
            "key": self._api_key,
        }
        response = self._http.get(_DISTANCE_MATRIX_URL, params=params)
        response.raise_for_status()
        data: dict[str, Any] = response.json()
        status = data.get("status", "")
        if status != "OK":
            raise DistanceMatrixError(status)
        lg.debug(
            f"DistanceMatrix returned {len(data.get('rows', []))} rows "
            f"x {len(destinations)} cols ({mode})",
        )
        return data
