"""Ingest router - accepts Takeout uploads (CSV / JSON / GeoJSON)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter
from fastapi import Depends
from fastapi import File
from fastapi import Form
from fastapi import HTTPException
from fastapi import Request
from fastapi import UploadFile
from fastapi import status
from fastapi.responses import HTMLResponse
from fastapi_tools.schemas.auth import SessionData

from places_tools.webapp.core.auth import get_current_user
from places_tools.webapp.core.dependencies import get_storage_service
from places_tools.webapp.schemas.api import IngestResponse
from places_tools.webapp.services.ingest_service import UnsupportedUploadError
from places_tools.webapp.services.ingest_service import ingest_upload
from places_tools.webapp.services.storage_service import StorageService

router = APIRouter(prefix="/api/ingest", tags=["ingest"])


@router.post("/takeout", response_model=IngestResponse)
async def ingest_takeout(
    user: Annotated[SessionData, Depends(get_current_user)],  # noqa: ARG001
    storage: Annotated[StorageService, Depends(get_storage_service)],
    file: Annotated[UploadFile, File(description="Takeout CSV/JSON/GeoJSON file.")],
    list_name: Annotated[str | None, Form()] = None,
) -> IngestResponse:
    """Parse and persist a Google Takeout upload as a new ``SavedList``."""
    filename = file.filename or "upload"
    content = await file.read()
    try:
        meta = ingest_upload(
            filename=filename,
            content=content,
            storage=storage,
            list_name=list_name,
        )
    except UnsupportedUploadError as exc:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=str(exc),
        ) from exc
    return IngestResponse(
        list_id=meta.list_id,
        name=meta.name,
        place_count=meta.place_count,
        ingested_at=meta.ingested_at,
    )


@router.post("/takeout/partial", response_class=HTMLResponse, include_in_schema=False)
async def ingest_takeout_partial(
    request: Request,
    user: Annotated[SessionData, Depends(get_current_user)],  # noqa: ARG001
    storage: Annotated[StorageService, Depends(get_storage_service)],
    file: Annotated[UploadFile, File(description="Takeout CSV/JSON/GeoJSON file.")],
    list_name: Annotated[str | None, Form()] = None,
) -> HTMLResponse:
    """HTMX-friendly variant: returns an HTML fragment describing the result."""
    filename = file.filename or "upload"
    content = await file.read()
    try:
        meta = ingest_upload(
            filename=filename,
            content=content,
            storage=storage,
            list_name=list_name,
        )
    except UnsupportedUploadError as exc:
        return request.app.state.templates.TemplateResponse(
            request,
            "partials/ingest_result.html",
            {"ok": False, "error": str(exc)},
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
        )
    return request.app.state.templates.TemplateResponse(
        request,
        "partials/ingest_result.html",
        {"ok": True, "meta": meta},
    )
