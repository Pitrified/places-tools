"""Neighbourhood clustering utilities.

Provides two clustering strategies:
- ``cluster_by_address``: groups places by an address component type
- ``cluster_by_proximity``: threshold-based spatial clustering
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from places_tools.geo.haversine import haversine
from places_tools.models.latlng import LatLng
from places_tools.models.neighbourhood import Neighbourhood

if TYPE_CHECKING:
    from places_tools.models.place import Place


def cluster_by_address(
    places: list[Place],
    level: str = "locality",
) -> dict[str, list[Place]]:
    """Group places by the value of an address component type.

    Places without ``address_components`` or without the requested type
    are placed under the key ``"Unknown"``.

    Args:
        places: Places to cluster.
        level: The ``types`` value to group by (e.g. ``"locality"``,
            ``"sublocality"``, ``"country"``).

    Returns:
        A dict mapping group name to list of places.
    """
    groups: dict[str, list[Place]] = {}
    for place in places:
        group_name = "Unknown"
        if place.address_components:
            for ac in place.address_components:
                if level in ac.types:
                    group_name = ac.long_name
                    break
        groups.setdefault(group_name, []).append(place)
    return groups


def cluster_by_proximity(
    places: list[Place],
    radius_km: float,
) -> list[Neighbourhood]:
    """Cluster places by geographic proximity using a simple threshold.

    Uses a greedy single-pass approach: for each unassigned place, start a
    new cluster and absorb all unassigned places within ``radius_km``.
    No ML dependencies.

    Places without a ``location`` are skipped.

    Args:
        places: Places to cluster.
        radius_km: Maximum distance (km) from the cluster seed for a
            place to be included.

    Returns:
        A list of ``Neighbourhood`` objects, each with a computed center.
    """
    located = [p for p in places if p.location is not None]
    assigned: set[int] = set()
    neighbourhoods: list[Neighbourhood] = []

    for i, seed in enumerate(located):
        if i in assigned:
            continue
        members = [seed]
        assigned.add(i)

        for j in range(i + 1, len(located)):
            if j in assigned:
                continue
            # seed.location and located[j].location are known non-None
            dist = haversine(seed.location, located[j].location)  # type: ignore[arg-type]
            if dist <= radius_km:
                members.append(located[j])
                assigned.add(j)

        # Compute center as the mean of member coordinates
        avg_lat = sum(m.location.lat for m in members) / len(members)  # type: ignore[union-attr]
        avg_lng = sum(m.location.lng for m in members) / len(members)  # type: ignore[union-attr]
        center = LatLng(lat=avg_lat, lng=avg_lng)

        # Name from the dominant locality of members, falling back to the
        # first member's address or display name.
        name = (
            _dominant_locality(members)
            or members[0].formatted_address
            or members[0].name
        )

        neighbourhoods.append(
            Neighbourhood(name=name, center=center, members=members),
        )

    return neighbourhoods


def _dominant_locality(places: list[Place]) -> str | None:
    """Return the most common ``locality`` long_name across ``places``.

    Returns ``None`` if no place exposes a ``locality`` address component.
    """
    counts: dict[str, int] = {}
    for place in places:
        if not place.address_components:
            continue
        for ac in place.address_components:
            if "locality" in ac.types:
                counts[ac.long_name] = counts.get(ac.long_name, 0) + 1
                break
    if not counts:
        return None
    return max(counts.items(), key=lambda kv: kv[1])[0]
