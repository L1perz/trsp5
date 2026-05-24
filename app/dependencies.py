from typing import Annotated

from fastapi import Depends, Header, HTTPException

from app.schemas import User
from app.storage import TaskStorage, storage


def get_current_user(
    x_user_id: Annotated[str | None, Header(alias="X-User-Id")] = None,
    x_user_role: Annotated[str, Header(alias="X-User-Role")] = "user",
) -> User:
    try:
        if x_user_id is None:
            raise ValueError
        user_id = int(x_user_id)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Invalid X-User-Id") from exc

    return User(id=user_id, role=x_user_role)


def require_admin(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin role required")
    return current_user


def get_storage() -> TaskStorage:
    return storage
