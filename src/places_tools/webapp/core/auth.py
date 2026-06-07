"""Authentication dependencies with dev-mode bypass.

In dev mode (``ENV_STAGE_TYPE=dev``) Google OAuth is disabled and a hardcoded
dev user is injected so the app starts with zero configuration. In prod mode
the standard ``fastapi-tools`` OAuth flow is used.
"""

from __future__ import annotations

from datetime import UTC
from datetime import datetime
from typing import Annotated

from fastapi import Cookie
from fastapi import Depends
from fastapi import Request
from fastapi_tools.exceptions import NotAuthenticatedException
from fastapi_tools.schemas.auth import SessionData

from places_tools.params.env_type import EnvStageType

_DEV_USER = SessionData(
    session_id="dev-session",
    user_id="dev-user",
    email="dev@localhost",
    name="Dev User",
    picture=None,
    created_at=datetime(2024, 1, 1, tzinfo=UTC),
    expires_at=datetime(2099, 12, 31, tzinfo=UTC),
)


def _is_dev_mode() -> bool:
    """Check if the app is running in dev stage."""
    return EnvStageType.from_env_var() == EnvStageType.DEV


async def _get_session_from_cookie(
    request: Request,
    session: Annotated[str | None, Cookie(alias="session")] = None,
) -> SessionData | None:
    """Extract session data from the cookie via the app's session store."""
    if not session:
        return None
    session_store = request.app.state.session_store
    return session_store.get_session(session)


async def get_current_user(
    session_data: Annotated[SessionData | None, Depends(_get_session_from_cookie)],
) -> SessionData:
    """Return the current authenticated user.

    Dev mode returns a fixed dev user. Prod mode requires a valid session.

    Args:
        session_data: Session resolved from cookie (prod mode).

    Returns:
        Authenticated ``SessionData``.

    Raises:
        NotAuthenticatedException: If no session is present in prod mode.
    """
    if _is_dev_mode():
        return _DEV_USER
    if session_data is None:
        raise NotAuthenticatedException
    return session_data


async def get_optional_user(
    session_data: Annotated[SessionData | None, Depends(_get_session_from_cookie)],
) -> SessionData | None:
    """Return the current user if present, otherwise None.

    Dev mode always returns the dev user.

    Args:
        session_data: Session resolved from cookie.

    Returns:
        ``SessionData`` or ``None``.
    """
    if _is_dev_mode():
        return _DEV_USER
    return session_data
