"""Search router - keyword + geo filter over stored places."""

from __future__ import annotations

from dataclasses import asdict
from typing import Annotated

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import Query
from fastapi import Request
from fastapi import status
from fastapi.responses import HTMLResponse
from fastapi_tools.schemas.auth import SessionData

from places_tools.geo.bbox import BoundingBox
from places_tools.models.latlng import LatLng
from places_tools.webapp.core.auth import get_current_user
from places_tools.webapp.core.dependencies import get_storage_service
from places_tools.webapp.schemas.api import SearchHitOut
from places_tools.webapp.schemas.api import SearchResponse
from places_tools.webapp.services.search_service import GeoFilter
from places_tools.webapp.services.search_service import SearchService
from places_tools.webapp.services.storage_service import StorageService

router = APIRouter(prefix="/api/search", tags=["search"])


def _parse_bbox(bbox: str | None) -> BoundingBox | None:
    """Parse ``sw_lat,sw_lng,ne_lat,ne_lng`` into a ``BoundingBox``."""
    if not bbox:
        return None
    parts = bbox.split(",")
    if len(parts) != 4:  # noqa: PLR2004
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="bbox must be 'sw_lat,sw_lng,ne_lat,ne_lng'",
        )
    try:
        sw_lat, sw_lng, ne_lat, ne_lng = (float(p) for p in parts)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="bbox values must be floats",
        ) from exc
    return BoundingBox(
        sw=LatLng(lat=sw_lat, lng=sw_lng),
        ne=LatLng(lat=ne_lat, lng=ne_lng),
    )


def _parse_near(near: str | None) -> LatLng | None:
    """Parse ``lat,lng`` into a ``LatLng``."""
    if not near:
        return None
    parts = near.split(",")
    if len(parts) != 2:  # noqa: PLR2004
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="near must be 'lat,lng'",
        )
    try:
        lat, lng = (float(p) for p in parts)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="near values must be floats",
        ) from exc
    return LatLng(lat=lat, lng=lng)


@router.get("", response_model=SearchResponse)
async def search(
    user: Annotated[SessionData, Depends(get_current_user)],  # noqa: ARG001
    storage: Annotated[StorageService, Depends(get_storage_service)],
    q: Annotated[str, Query(description="Keyword filter (case-insensitive).")] = "",
    bbox: Annotated[
        str | None,
        Query(description="Bounding box 'sw_lat,sw_lng,ne_lat,ne_lng'."),
    ] = None,
    near: Annotated[
        str | None,
        Query(description="Anchor point 'lat,lng' for radius search."),
    ] = None,
    radius_km: Annotated[
        float | None,
        Query(description="Radius around 'near', in kilometres.", ge=0),
    ] = None,
    limit: Annotated[int, Query(ge=1, le=2000)] = 200,
) -> SearchResponse:
    """Run a keyword + geo search over every stored place."""
    geo = GeoFilter(
        bbox=_parse_bbox(bbox),
        near=_parse_near(near),
        radius_km=radius_km,
    )
    svc = SearchService(storage=storage)
    hits = svc.search(query=q, geo=geo, limit=limit)
    return SearchResponse(
        query=q,
        count=len(hits),
        hits=[SearchHitOut(**asdict(hit)) for hit in hits],
    )


@router.get("/partial", response_class=HTMLResponse, include_in_schema=False)
async def search_partial(
    request: Request,
    user: Annotated[SessionData, Depends(get_current_user)],  # noqa: ARG001
    storage: Annotated[StorageService, Depends(get_storage_service)],
    q: Annotated[str, Query()] = "",
    near: Annotated[str | None, Query()] = None,
    radius_km: Annotated[float | None, Query(ge=0)] = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
) -> HTMLResponse:
    """HTMX-friendly partial: returns a results list fragment."""
    geo = GeoFilter(near=_parse_near(near), radius_km=radius_km)
    svc = SearchService(storage=storage)
    hits = svc.search(query=q, geo=geo, limit=limit)
    return request.app.state.templates.TemplateResponse(
        request,
        "partials/search_results.html",
        {"query": q, "hits": hits},
    )
