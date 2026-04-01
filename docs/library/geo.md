# Geo utilities

The `places_tools.geo` package provides distance, filtering, and clustering functions.

## Haversine distance

`haversine(a, b)` computes the great-circle distance in kilometres between two `LatLng` points using the Haversine formula (earth radius 6371 km).

```python
from places_tools.geo.haversine import haversine
from places_tools.models.latlng import LatLng

d = haversine(
    LatLng(lat=51.5074, lng=-0.1278),
    LatLng(lat=48.8566, lng=2.3522),
)
# ~343 km
```

## Bounding box filter

`BoundingBox` is a Pydantic model with `sw` (south-west) and `ne` (north-east) corners. `filter_by_bbox(places, bbox)` returns only those places whose location falls within the box (inclusive).

```python
from places_tools.geo.bbox import BoundingBox, filter_by_bbox

bbox = BoundingBox(
    sw=LatLng(lat=51.0, lng=-0.5),
    ne=LatLng(lat=52.0, lng=0.5),
)
london_places = filter_by_bbox(all_places, bbox)
```

## Clustering

**`cluster_by_address(places, level="locality")`** groups places by a matching `address_component` type. Places without the matching component go into an `"Unknown"` group.

**`cluster_by_proximity(places, radius_km=1.0)`** performs greedy single-pass proximity clustering. Each cluster becomes a `Neighbourhood` with a centroid and member list.
