from typing import Annotated

from fastapi import Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User
from app.services.visibility import is_admin

DB = Annotated[Session, Depends(get_db)]


def _session_user(request: Request, db: Session) -> User | None:
    """Resolve the signed-in user, honoring session revocation.

    `session_version` is copied into the session at login. Bumping the user's
    column (or rotating SESSION_SECRET) invalidates every outstanding cookie
    without needing a server-side session store.
    """
    user_id = request.session.get("user_id")
    if user_id is None:
        return None
    user = db.scalar(select(User).where(User.id == user_id))
    if user is None:
        return None
    if request.session.get("session_version") != user.session_version:
        request.session.clear()
        return None
    return user


def get_current_user(request: Request, db: DB) -> User:
    user = _session_user(request, db)
    if user is None:
        raise HTTPException(status_code=401, detail="Not logged in")
    return user


# Annotations are evaluated when a module is imported on Python < 3.14, so each
# alias below must be defined before the dependency that annotates with it.
CurrentUser = Annotated[User, Depends(get_current_user)]


def get_optional_user(request: Request, db: DB) -> User | None:
    return _session_user(request, db)

OptionalUser = Annotated[User | None, Depends(get_optional_user)]


def get_current_admin(user: CurrentUser) -> User:
    if not is_admin(user):
        raise HTTPException(status_code=403, detail="Admin access required")
    return user


AdminUser = Annotated[User, Depends(get_current_admin)]


def public_user(user: User) -> dict:
    return {"id": user.id, "username": user.username, "name": user.name, "avatar_url": user.avatar_url}


__all__ = [
    "get_current_user",
    "get_optional_user",
    "get_current_admin",
    "public_user",
    "get_db",
    "DB",
    "CurrentUser",
    "OptionalUser",
    "AdminUser",
]
