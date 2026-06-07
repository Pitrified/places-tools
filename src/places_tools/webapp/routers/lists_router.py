"""Lists router - browse and read stored SavedLists."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status
from fastapi_tools.schemas.auth import SessionData

from places_tools.models.saved_list import SavedList
from places_tools.webapp.core.auth import get_current_user
from places_tools.webapp.core.dependencies import get_storage_service
from places_tools.webapp.schemas.api import ListSummary
from places_tools.webapp.services.storage_service import ListNotFoundError
from places_tools.webapp.services.storage_service import StorageService

router = APIRouter(prefix="/api/lists", tags=["lists"])


@router.get("", response_model=list[ListSummary])
async def list_all(
    user: Annotated[SessionData, Depends(get_current_user)],  # noqa: ARG001
    storage: Annotated[StorageService, Depends(get_storage_service)],
) -> list[ListSummary]:
    """Return summaries for every stored list."""
    return [
        ListSummary(
            list_id=m.list_id,
            name=m.name,
            place_count=m.place_count,
            ingested_at=m.ingested_at,
        )
        for m in storage.list_all()
    ]


@router.get("/{list_id}", response_model=SavedList)
async def get_list(
    list_id: str,
    user: Annotated[SessionData, Depends(get_current_user)],  # noqa: ARG001
    storage: Annotated[StorageService, Depends(get_storage_service)],
) -> SavedList:
    """Return a single stored SavedList."""
    try:
        return storage.load_list(list_id)
    except ListNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"List not found: {list_id}",
        ) from exc


@router.delete("/{list_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_list(
    list_id: str,
    user: Annotated[SessionData, Depends(get_current_user)],  # noqa: ARG001
    storage: Annotated[StorageService, Depends(get_storage_service)],
) -> None:
    """Delete a stored SavedList by id."""
    storage.delete_list(list_id)
