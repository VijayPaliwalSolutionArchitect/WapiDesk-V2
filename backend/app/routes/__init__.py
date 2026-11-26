"""FastAPI routers package for WapiDesk V2."""

from .channels import router as channels_router
from .actions import router as actions_router
from .desk import router as desk_router
from .ops import router as ops_router
from .admin import router as admin_router

__all__ = ["channels_router", "actions_router", "desk_router", "ops_router", "admin_router"]
