"""Places router - read enriched Place records."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status
from fastapi_tools.schemas.auth import SessionData

from places_tools.models.place import Place
from places_tools.webapp.core.auth import get_current_user
from places_tools.webapp.core.dependencies import get_storage_service
from places_tools.webapp.services.storage_service import PlaceNotFoundError
from places_tools.webapp.services.storage_service import StorageService

router = APIRouter(prefix="/api/places", tags=["places"])


@router.get("/{place_id}", response_model=Place)
async def get_place(
    place_id: str,
    user: Annotated[SessionData, Depends(get_current_user)],  # noqa: ARG001
    storage: Annotated[StorageService, Depends(get_storage_service)],
) -> Place:
    """Return a single enriched Place by id."""
    try:
        return storage.load_place(place_id)
    except PlaceNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Place not found: {place_id}",
        ) from exc
