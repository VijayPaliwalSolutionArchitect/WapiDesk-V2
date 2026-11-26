"""Admin console endpoints for WapiDesk V2: stats, model budgets, and system configuration."""

from __future__ import annotations
from fastapi import APIRouter, Depends, Request
from ..ai_router import global_router
from ..config import settings
from ..storage import Store

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


def get_store(request: Request) -> Store:
    return request.app.state.store


@router.get("/stats")
def get_admin_stats(store: Store = Depends(get_store)):
    cur = store.conn.cursor()
    cur.execute("SELECT COUNT(*) FROM conversations")
    total_convs = cur.fetchone()[0]
    
    cur.execute("SELECT COUNT(*) FROM complaints WHERE status != 'resolved'")
    open_complaints = cur.fetchone()[0]
    
    cur.execute("SELECT COUNT(*) FROM bookings WHERE status = 'confirmed'")
    active_bookings = cur.fetchone()[0]
    
    csat = store.get_csat_stats()
    ledger = global_router.ledger.get_summary()

    return {
        "total_conversations": total_convs,
        "open_complaints": open_complaints,
        "active_bookings": active_bookings,
        "csat_average": csat["average"],
        "csat_count": csat["count"],
        "total_ai_spend_usd": ledger["total_spend_usd"],
        "total_ai_calls": ledger["total_calls"],
        "window_enforcement_enabled": settings.enforce_24h_window,
    }


@router.get("/models")
def get_model_budget_overview():
    return {
        "pools": {k: [m for m in v] for k, v in global_router.pools.items()},
        "ledger": global_router.ledger.get_summary(),
        "tenant_caps": global_router.tenant_hard_caps,
        "tenant_spend": global_router.tenant_current_spend,
    }


@router.get("/settings")
def get_system_settings():
    return {
        "app_name": settings.app_name,
        "app_version": settings.app_version,
        "whatsapp_phone_number_id": settings.whatsapp_phone_number_id,
        "enforce_24h_window": settings.enforce_24h_window,
        "session_timeout_hours": settings.session_timeout_hours,
        "default_hours": settings.default_hours,
        "qa_confidence_threshold": settings.qa_confidence_threshold,
    }
