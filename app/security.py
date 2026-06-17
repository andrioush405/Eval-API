from fastapi import Header, HTTPException, status
from starlette.requests import Request

from .config import settings


def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    """FastAPI dependency for REST write routes. A no-op when no key is configured."""
    if settings.api_key and x_api_key != settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid or missing API key",
        )


def check_api_key(request: Request) -> None:
    """Same check for GraphQL mutations, called from inside the resolver."""
    if settings.api_key and request.headers.get("x-api-key") != settings.api_key:
        raise PermissionError("invalid or missing API key")
