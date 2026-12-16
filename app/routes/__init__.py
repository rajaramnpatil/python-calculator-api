"""API routers for the FastAPI application."""

from app.routes.users import router as user_router

__all__ = ["user_router"]