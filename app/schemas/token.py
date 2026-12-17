"""Response schema for access-token authentication."""

from typing import Literal

from app.schemas.base import BaseSchema
from app.schemas.user import UserRead


class TokenRead(BaseSchema):
    """Login response containing a signed access token and public user data."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"
    user: UserRead
