"""HTML page routes (Jinja2 + HTMX)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import Request
from fastapi import status
from fastapi.responses import HTMLResponse
from fastapi_tools.schemas.auth import SessionData

from places_tools.webapp.core.auth import get_current_user
from places_tools.webapp.core.dependencies import get_storage_service
from places_tools.webapp.services.storage_service import ListNotFoundError
from places_tools.webapp.services.storage_service import PlaceNotFoundError
from places_tools.webapp.services.storage_service import StorageService

router = APIRouter(tags=["pages"])


def _templates(request: Request):  # noqa: ANN202
    """Return the configured Jinja2 templates from app state."""
    return request.app.state.templates


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
async def home(
    request: Request,
    user: Annotated[SessionData, Depends(get_current_user)],
    storage: Annotated[StorageService, Depends(get_storage_service)],
) -> HTMLResponse:
    """Render the home page with a summary of stored lists."""
    lists = storage.list_all()
    return _templates(request).TemplateResponse(
        request,
        "pages/home.html",
        {"user": user, "lists": lists, "active_page": "home"},
    )


@router.get("/ingest", response_class=HTMLResponse, include_in_schema=False)
async def ingest_page(
    request: Request,
    user: Annotated[SessionData, Depends(get_current_user)],
) -> HTMLResponse:
    """Render the upload page."""
    return _templates(request).TemplateResponse(
        request,
        "pages/ingest.html",
        {"user": user, "active_page": "ingest"},
    )


@router.get("/lists/{list_id}", response_class=HTMLResponse, include_in_schema=False)
async def list_map(
    request: Request,
    list_id: str,
    user: Annotated[SessionData, Depends(get_current_user)],
    storage: Annotated[StorageService, Depends(get_storage_service)],
) -> HTMLResponse:
    """Render the Leaflet map for a single SavedList."""
    try:
        meta = storage.load_list_meta(list_id)
        saved_list = storage.load_list(list_id)
    except ListNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"List not found: {list_id}",
        ) from exc
    return _templates(request).TemplateResponse(
        request,
        "pages/map.html",
        {
            "user": user,
            "meta": meta,
            "saved_list": saved_list,
            "active_page": "lists",
        },
    )


@router.get("/places/{place_id}", response_class=HTMLResponse, include_in_schema=False)
async def place_detail(
    request: Request,
    place_id: str,
    user: Annotated[SessionData, Depends(get_current_user)],
    storage: Annotated[StorageService, Depends(get_storage_service)],
) -> HTMLResponse:
    """Render an enriched Place detail page."""
    try:
        place = storage.load_place(place_id)
    except PlaceNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Place not found: {place_id}",
        ) from exc
    return _templates(request).TemplateResponse(
        request,
        "pages/place_detail.html",
        {"user": user, "place": place, "active_page": "places"},
    )


@router.get("/search", response_class=HTMLResponse, include_in_schema=False)
async def search_page(
    request: Request,
    user: Annotated[SessionData, Depends(get_current_user)],
) -> HTMLResponse:
    """Render the search page (results come in via HTMX from /api/search)."""
    return _templates(request).TemplateResponse(
        request,
        "pages/search.html",
        {"user": user, "active_page": "search"},
    )
