"""Custom exceptions for Places API clients."""


class PlaceNotFoundError(Exception):
    """Raised when the Find Place API returns an error status.

    Args:
        query: The search query that failed.
        status: The API response status string.
    """

    def __init__(self, query: str, status: str) -> None:
        """Initialize with the failed query and API status."""
        self.query = query
        self.status = status
        super().__init__(f"Find Place failed for '{query}': status={status}")


class PlaceDetailsError(Exception):
    """Raised when the Place Details API returns an error status.

    Args:
        place_id: The place ID that was queried.
        status: The API response status string.
    """

    def __init__(self, place_id: str, status: str) -> None:
        """Initialize with the failed place_id and API status."""
        self.place_id = place_id
        self.status = status
        super().__init__(f"Place Details failed for '{place_id}': status={status}")
