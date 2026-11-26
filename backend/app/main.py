"""FastAPI application entrypoint for WapiDesk V2."""

from __future__ import annotations
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .storage import Store
from .services import SupportAgent
from .routes import (
    channels_router,
    actions_router,
    desk_router,
    ops_router,
    admin_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize persistent storage and agent only if not already set by test fixture
    if not hasattr(app.state, "store") or app.state.store is None:
        app.state.store = Store(settings.database_url)
    if not hasattr(app.state, "agent") or app.state.agent is None:
        app.state.agent = SupportAgent(app.state.store, settings)
    yield
    # Cleanup connection if needed
    if hasattr(app.state, "store") and app.state.store and hasattr(app.state.store, "conn"):
        try:
            app.state.store.conn.close()
        except Exception:
            pass


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Sovereign WhatsApp Customer Care Hub & Multi-Agent Desk with Meta 24-hr Window Governance",
    lifespan=lifespan,
)

# CORS configuration for modern React 18 frontends
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# System health probes
@app.get("/health")
@app.get("/healthz")
def health_check():
    return {
        "status": "ok",
        "service": "WapiDesk V2",
        "version": settings.app_version,
        "enforce_24h_window": settings.enforce_24h_window,
    }


@app.get("/readyz")
def readiness_check():
    return {"status": "ready", "database": "connected"}


# Include domain routers
app.include_router(channels_router)
app.include_router(actions_router)
app.include_router(desk_router)
app.include_router(ops_router)
app.include_router(admin_router)
